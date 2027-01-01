from __future__ import annotations

import json
from pathlib import Path

import pytest
from PIL import Image

from pymo import cli, validate
from pymo.action_log import action_log_path
from pymo.config import load_config
from pymo.file_safety import FileState


def picture(path: Path, *, full: bool = True) -> validate.ValidationResult:
    candidate = validate.MediaCandidate(
        path.parent, path, FileState.capture(path), "picture", "picture", "picture"
    )
    return validate.validate_image(candidate, full, hash_content=True)


@pytest.mark.parametrize("suffix", [".heic", ".HEIF"])
@pytest.mark.parametrize("full", [False, True])
def test_jpeg_in_protected_name_is_decoded(tmp_path, suffix, full):
    path = tmp_path / ("sample" + suffix)
    Image.new("RGB", (3, 2), "blue").save(path, "JPEG")
    result = picture(path, full=full)
    assert [(f.code, f.severity) for f in result.findings] == [
        ("extension_content_mismatch", "warning")
    ]
    assert result.byte_sha256
    path.write_bytes(path.read_bytes()[:70])
    assert "invalid_image" in [f.code for f in picture(path, full=full).findings]


def test_protected_jpeg_truncated_after_header_fails_full_decode(tmp_path):
    path = tmp_path / "late.heic"
    Image.new("RGB", (100, 100), "purple").save(path, "JPEG")
    path.write_bytes(path.read_bytes()[:-30])
    assert "invalid_image" in [f.code for f in picture(path).findings]


@pytest.mark.parametrize("brand", [b"heic", b"mif1"])
def test_recognized_container_without_decoder_is_unassessed(
    tmp_path, monkeypatch, brand
):
    # A type box only tests recognition. It is not a decodable image.
    path = tmp_path / "container.heif"
    path.write_bytes(b"\x00\x00\x00\x18ftyp" + brand + b"\0\0\0\0mif1heic")
    supported = dict(Image.registered_extensions())
    for key in (".heic", ".heif"):
        supported.pop(key, None)
    monkeypatch.setattr(Image, "registered_extensions", lambda: supported)
    assert [(f.code, f.severity) for f in picture(path).findings] == [
        ("unsupported_image_format", "warning")
    ]


def test_protected_jpegs_correct_even_when_aliases_preserved(tmp_path, run_script):
    paths = [tmp_path / ("photo" + ext) for ext in (".HEIC", ".heif", ".jpe", ".JFIF")]
    for i, path in enumerate(paths):
        Image.new("RGB", (2, 2), (i * 50, 0, 0)).save(path, "JPEG")
    before = [p.read_bytes() for p in paths]
    result = run_script(
        "correct_extensions.py", tmp_path, "--preserve-valid-extensions", "--apply"
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert (
        "Corrected 2 media extension(s) and normalized 0 valid extension(s)."
        in result.stdout
    )
    assert (tmp_path / "photo.jpg").read_bytes() == before[0]
    assert (tmp_path / "photo (1).jpg").read_bytes() == before[1]
    assert not any(path.exists() for path in paths[:2])
    assert action_log_path(tmp_path).exists()
    for path, payload in zip(paths[2:], before[2:], strict=True):
        assert path.read_bytes() == payload
        assert not picture(path).findings
    assert (
        run_script("correct_extensions.py", tmp_path, "--undo", "--apply").returncode
        == 0
    )
    assert [p.read_bytes() for p in paths] == before


def test_image_scope_reconciles_synonyms_exclusions_and_skips(tmp_path, run_script):
    pics = tmp_path / "pics"
    pics.mkdir()
    jpeg = pics / "private.jpg"
    Image.new("RGB", (4, 3), "green").save(jpeg)
    data = jpeg.read_bytes()
    (pics / "other.JFIF").write_bytes(data)
    # Insert a JPEG comment segment without changing any pixel.
    (pics / "variant.jpe").write_bytes(data[:2] + b"\xff\xfe\x00\x05abc" + data[2:])
    protected = pics / "protected.heic"
    protected.write_bytes(data)
    (pics / "damaged.jfif").write_bytes(data[:70])
    (pics / ".DS_Store").write_bytes(b"ignored")
    before = {p.name: p.read_bytes() for p in pics.iterdir()}
    for flag in [(), ("--apply",)]:
        result = run_script("find_image_duplicates.py", tmp_path, "--summary", *flag)
        assert result.returncode == 0, result.stdout + result.stderr
        assert (
            "5 regular, 4 eligible, 1 excluded, 3 compared, 1 skipped" in result.stdout
        )
        assert "2 duplicate(s) from 1 group(s)" in result.stdout
        assert all(name not in result.stdout + result.stderr for name in before)
        assert protected.read_bytes() == data
        if not flag:
            assert not action_log_path(tmp_path).exists()
    assert len(list((tmp_path / "dups" / "pics").iterdir())) == 2
    assert (
        run_script("find_image_duplicates.py", tmp_path, "--undo", "--apply").returncode
        == 0
    )
    assert before == {p.name: p.read_bytes() for p in pics.iterdir()}


def test_all_excluded_is_different_from_empty(tmp_path, run_script):
    pics = tmp_path / "pics"
    pics.mkdir()
    Image.new("RGB", (2, 2)).save(pics / "hidden.heif", "JPEG")
    result = run_script("find_image_duplicates.py", tmp_path, "--summary")
    assert result.returncode == 0
    assert "1 regular, 0 eligible, 1 excluded, 0 compared, 0 skipped" in result.stdout
    assert "hidden.heif" not in result.stdout
    assert not action_log_path(tmp_path).exists()


def test_packaged_jpeg_synonyms_are_all_eligible(tmp_path):
    cfg = load_config(tmp_path)
    assert (
        set(cfg.extension_correction.image_formats["JPEG"])
        <= cfg.image_duplicates.extensions
    )
    assert not {".heic", ".heif"} & cfg.image_duplicates.extensions


def test_truncated_type_box_is_not_credible_format_evidence(tmp_path):
    path = tmp_path / "broken.heic"
    path.write_bytes(b"\x00\x00\x00\x18ftypheic\0\0\0\0")
    assert [f.code for f in picture(path).findings] == ["invalid_image"]


@pytest.mark.parametrize("full", [False, True])
def test_heif_type_box_cannot_downgrade_a_failed_jpeg(tmp_path, full):
    path = tmp_path / "broken.jpg"
    path.write_bytes(b"\x00\x00\x00\x18ftypheic\0\0\0\0mif1heic")
    assert [(f.code, f.severity) for f in picture(path, full=full).findings] == [
        ("invalid_image", "error")
    ]


def test_decoder_failure_is_not_downgraded_when_registered(tmp_path, monkeypatch):
    path = tmp_path / "broken.heic"
    path.write_bytes(b"\x00\x00\x00\x18ftypheic\0\0\0\0mif1heic")
    registered = {**Image.registered_extensions(), ".heic": "HEIF"}
    monkeypatch.setattr(Image, "registered_extensions", lambda: registered)
    assert [f.code for f in picture(path).findings] == ["invalid_image"]


def test_registered_heif_decoder_invalidates_unsupported_cache(
    tmp_path, monkeypatch, capsys
):
    path = tmp_path / "photo.heic"
    path.write_bytes(b"\x00\x00\x00\x18ftypheic\0\0\0\0mif1heic")
    monkeypatch.setattr(
        validate.Classifier, "classify", lambda *_: ("picture", "image/heic")
    )
    registered = dict(Image.registered_extensions())
    registered.pop(".heic", None)
    registered.pop(".heif", None)
    monkeypatch.setattr(Image, "registered_extensions", lambda: registered)
    # Use the public dispatcher so JSON logging is configured for each call.
    assert cli.main(["validate", str(tmp_path), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["health"]["files_with_warnings"] == 1
    registered[".heic"] = "HEIF"
    assert cli.main(["validate", str(tmp_path), "--reuse-validation", "--json"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["cache"]["records_reused"] == 0
    assert report["health"]["files_with_errors"] == 1


def test_validation_full_reuse_reports_actual_protected_mismatch(tmp_path, run_script):
    path = tmp_path / "protected.HEIC"
    Image.new("RGB", (3, 2), "green").save(path, "JPEG")
    for flags, hits in [((), 0), (("--reuse-validation",), 1)]:
        result = run_script(
            "validate.py", tmp_path, "--full", "--json", "--show-files", *flags
        )
        assert result.returncode == 0
        report = json.loads(result.stdout)
        assert report["cache"]["records_reused"] == hits
        assert [f["code"] for f in report["finding_files"]] == [
            "extension_content_mismatch"
        ]
        assert "JPEG" in report["finding_files"][0]["description"]
