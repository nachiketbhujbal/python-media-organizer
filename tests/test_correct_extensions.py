from __future__ import annotations

import errno
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
from PIL import Image

from pymo import correct_extensions, discovery
from pymo.action_log import action_log_path
from pymo.config import load_config


def make_transport_stream(path: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg is not None, "the release test environment requires FFmpeg"
    result = subprocess.run(
        [
            ffmpeg,
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=c=blue:s=16x16:d=0.25",
            "-c:v",
            "mpeg2video",
            "-f",
            "mpegts",
            "-y",
            str(path),
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr


def make_mp4(path: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg is not None, "the release test environment requires FFmpeg"
    result = subprocess.run(
        [
            ffmpeg,
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=c=green:s=16x16:d=0.25",
            "-c:v",
            "mpeg4",
            "-f",
            "mp4",
            "-y",
            str(path),
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr


def make_raw_mpeg_video(path: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg is not None, "the release test environment requires FFmpeg"
    result = subprocess.run(
        [
            ffmpeg,
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=c=yellow:s=16x16:d=0.25",
            "-c:v",
            "mpeg2video",
            "-f",
            "mpeg2video",
            "-y",
            str(path),
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr


def make_asf_audio_with_cover(path: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg is not None, "the release test environment requires FFmpeg"
    result = subprocess.run(
        [
            ffmpeg,
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=440:duration=0.25",
            "-f",
            "lavfi",
            "-i",
            "color=c=purple:s=16x16:d=0.25",
            "-map",
            "0:a",
            "-map",
            "1:v",
            "-c:a",
            "wmav2",
            "-c:v",
            "mjpeg",
            "-f",
            "asf",
            "-y",
            str(path),
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr


def make_truncated_image(path: Path, format_name: str) -> None:
    image = Image.new("RGB", (64, 64))
    image.putdata(
        [
            ((index * 17) % 256, (index * 31) % 256, (index * 47) % 256)
            for index in range(64 * 64)
        ]
    )
    image.save(path, format=format_name)
    payload = path.read_bytes()
    path.write_bytes(payload[: len(payload) // 2])


def test_image_correction_is_preview_first_logged_and_reversible(
    tmp_path: Path, run_script
) -> None:
    root = tmp_path / "collection"
    incoming = root / "incoming"
    incoming.mkdir(parents=True)
    source = incoming / "garden.jpg"
    Image.new("RGB", (3, 2), "blue").save(source, format="PNG")
    original_bytes = source.read_bytes()

    preview = run_script("correct_extensions.py", root)

    assert preview.returncode == 0, preview.stdout + preview.stderr
    assert "would correct extension" in preview.stdout
    assert "garden.png" in preview.stdout
    assert source.read_bytes() == original_bytes
    assert not action_log_path(root).exists()

    applied = run_script("correct_extensions.py", root, "--apply")

    target = incoming / "garden.png"
    assert applied.returncode == 0, applied.stdout + applied.stderr
    assert not source.exists()
    assert target.read_bytes() == original_bytes
    events = [
        json.loads(line)
        for line in action_log_path(root).read_text(encoding="utf-8").splitlines()
    ]
    assert events[0]["tool"] == "correct_extensions"
    assert events[1]["action"]["operation"] == "RENAME"

    undo_preview = run_script("correct_extensions.py", root, "--undo")
    assert undo_preview.returncode == 0
    assert target.exists()

    undone = run_script("correct_extensions.py", root, "--undo", "--apply")
    assert undone.returncode == 0, undone.stdout + undone.stderr
    assert source.read_bytes() == original_bytes
    assert not target.exists()


def test_valid_jpeg_synonyms_can_be_preserved(tmp_path: Path, run_script) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    jpeg = root / "photo.jpeg"
    Image.new("RGB", (2, 2), "red").save(jpeg, format="JPEG")

    result = run_script(
        "correct_extensions.py", root, "--apply", "--preserve-valid-extensions"
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Corrected 0 media extension(s)" in result.stdout
    assert "Already truthful: 1 media file(s)" in result.stdout
    assert jpeg.exists()
    assert not action_log_path(root).exists()


@pytest.mark.parametrize("extension", [".dng", ".cr2", ".nef", ".tif", ".tiff"])
def test_tiff_container_extensions_remain_ambiguous(
    tmp_path: Path, run_script, extension: str
) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / f"raw-shot{extension}"
    Image.new("RGB", (3, 2), "green").save(source, format="TIFF")
    original_bytes = source.read_bytes()

    result = run_script("correct_extensions.py", root, "--apply")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Corrected 0 media extension(s)" in result.stdout
    assert "Unsupported or ambiguous extension evidence: 1" in result.stdout
    assert source.read_bytes() == original_bytes
    assert not (root / "raw-shot (1).tif").exists()
    assert not action_log_path(root).exists()


def test_correction_uses_collision_safe_numbering(tmp_path: Path, run_script) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "photo.jpg"
    occupied = root / "photo.png"
    Image.new("RGB", (2, 2), "blue").save(source, format="PNG")
    Image.new("RGB", (2, 2), "green").save(occupied, format="PNG")
    occupied_bytes = occupied.read_bytes()

    result = run_script("correct_extensions.py", root, "--apply")

    assert result.returncode == 0, result.stdout + result.stderr
    assert (root / "photo (1).png").exists()
    assert occupied.read_bytes() == occupied_bytes


def test_real_transport_stream_receives_canonical_ts_extension(
    tmp_path: Path, run_script
) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "clip.mp4"
    make_transport_stream(source)
    original_bytes = source.read_bytes()

    result = run_script("correct_extensions.py", root, "--apply")

    target = root / "clip.ts"
    assert result.returncode == 0, result.stdout + result.stderr
    assert target.read_bytes() == original_bytes
    assert not source.exists()


def test_raw_mpeg_elementary_stream_remains_ambiguous(
    tmp_path: Path, run_script
) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "clip.m2v"
    make_raw_mpeg_video(source)
    original_bytes = source.read_bytes()

    result = run_script("correct_extensions.py", root, "--apply")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Corrected 0 media extension(s)" in result.stdout
    assert "Unsupported or ambiguous extension evidence: 1" in result.stdout
    assert source.read_bytes() == original_bytes
    assert not (root / "clip.mpeg").exists()
    assert not action_log_path(root).exists()


def test_audio_primary_asf_with_cover_art_remains_ambiguous(
    tmp_path: Path, run_script
) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "song.wma"
    make_asf_audio_with_cover(source)
    original_bytes = source.read_bytes()

    result = run_script("correct_extensions.py", root, "--apply")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Corrected 0 media extension(s)" in result.stdout
    assert "Unsupported or ambiguous extension evidence: 1" in result.stdout
    assert source.read_bytes() == original_bytes
    assert not (root / "song.asf").exists()
    assert not action_log_path(root).exists()


def test_missing_ffprobe_stops_before_state(tmp_path: Path, run_script) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "clip.mp4"
    make_transport_stream(source)

    result = run_script(
        "correct_extensions.py", root, "--ffprobe", root / "missing-ffprobe"
    )

    assert result.returncode == 2
    assert source.exists()
    assert not action_log_path(root).exists()


def test_shared_video_family_is_left_ambiguous(tmp_path: Path, run_script) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "clip.ts"
    make_mp4(source)
    original_bytes = source.read_bytes()

    result = run_script("correct_extensions.py", root, "--apply")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Corrected 0 media extension(s)" in result.stdout
    assert (
        "Unsupported or ambiguous extension evidence: 1 media file(s)" in result.stdout
    )
    assert source.read_bytes() == original_bytes
    assert not action_log_path(root).exists()


def test_non_media_ts_never_invokes_ffprobe(tmp_path: Path, run_script) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "component.ts"
    source.write_text("export const answer = 42;\n", encoding="utf-8")

    result = run_script(
        "correct_extensions.py", root, "--ffprobe", root / "missing-ffprobe"
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Would correct 0 media extension(s)" in result.stdout
    assert source.exists()
    assert not action_log_path(root).exists()


def test_custom_classification_extension_remains_untouched(
    tmp_path: Path, run_script
) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "photo.garden"
    Image.new("RGB", (2, 2), "blue").save(source, format="PNG")
    original_bytes = source.read_bytes()
    (root / ".pymo.toml").write_text(
        'version = 1\n[classification]\nimage_extensions = [".garden"]\n',
        encoding="utf-8",
    )

    result = run_script("correct_extensions.py", root, "--apply")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Corrected 0 media extension(s)" in result.stdout
    assert "Unsupported or ambiguous extension evidence: 1" in result.stdout
    assert source.read_bytes() == original_bytes
    assert not (root / "photo.png").exists()
    assert not action_log_path(root).exists()


def test_corrupt_media_is_counted_and_left_untouched(
    tmp_path: Path, run_script
) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "broken.jpg"
    # Keep a meaningful image signature so classification reaches the decoder;
    # arbitrary damaged bytes may truthfully classify as non-media instead.
    source.write_bytes(b"\x89PNG\r\n\x1a\nnot-a-complete-image")

    result = run_script("correct_extensions.py", root, "--apply")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Corrected 0 media extension(s)" in result.stdout
    assert "could not be inspected conclusively: 1 file(s)" in result.stdout
    assert source.exists()
    assert not action_log_path(root).exists()


@pytest.mark.parametrize("format_name", ["AVIF", "BMP", "GIF", "JPEG", "PNG", "WEBP"])
def test_truncated_mapped_image_formats_remain_untouched(
    tmp_path: Path, run_script, format_name: str
) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    false_extension = ".png" if format_name == "JPEG" else ".jpg"
    source = root / f"broken{false_extension}"
    make_truncated_image(source, format_name)
    original_bytes = source.read_bytes()

    result = run_script("correct_extensions.py", root, "--apply")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Corrected 0 media extension(s)" in result.stdout
    assert "could not be inspected conclusively: 1 file(s)" in result.stdout
    assert source.read_bytes() == original_bytes
    assert not action_log_path(root).exists()


def test_extensionless_image_receives_canonical_extension(
    tmp_path: Path, run_script
) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "photo"
    Image.new("RGB", (2, 2), "blue").save(source, format="JPEG")

    result = run_script("correct_extensions.py", root)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "would correct extension" in result.stdout
    assert str(root / "photo.jpg") in result.stdout
    assert source.exists()
    assert not action_log_path(root).exists()


def test_dups_and_ignored_files_remain_private_and_untouched(
    tmp_path: Path, run_script
) -> None:
    root = tmp_path / "collection"
    duplicate = root / "dups" / "pics" / "duplicate.jpg"
    ignored = root / "incoming" / "private.jpg"
    duplicate.parent.mkdir(parents=True)
    ignored.parent.mkdir()
    Image.new("RGB", (2, 2), "blue").save(duplicate, format="PNG")
    Image.new("RGB", (2, 2), "green").save(ignored, format="PNG")
    (root / ".pymo.toml").write_text(
        'version = 1\n[ignore]\nfiles = ["private.jpg"]\n', encoding="utf-8"
    )

    result = run_script("correct_extensions.py", root, "--apply")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Ignored by configuration: 2 path(s)." in result.stdout
    assert "private.jpg" not in result.stdout
    assert duplicate.exists()
    assert ignored.exists()
    assert not action_log_path(root).exists()


def test_incomplete_discovery_stops_before_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "photo.jpg"
    Image.new("RGB", (2, 2), "blue").save(source, format="PNG")

    def incomplete_walk(_root: Path, *, topdown: bool, onerror):
        assert topdown
        yield str(root), [], [source.name]
        onerror(OSError(errno.EACCES, "permission denied", str(root / "closed")))

    monkeypatch.setattr(discovery.os, "walk", incomplete_walk)

    assert correct_extensions.main([str(root), "--apply"]) == 1
    assert source.exists()
    assert not action_log_path(root).exists()


def test_concurrent_change_stops_before_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "photo.jpg"
    Image.new("RGB", (2, 2), "blue").save(source, format="PNG")
    inspect = correct_extensions.inspect_image_format

    def replace_after_inspection(descriptor: int) -> str:
        result = inspect(descriptor)
        replacement = root / "replacement.jpg"
        Image.new("RGB", (2, 2), "red").save(replacement, format="JPEG")
        os.replace(replacement, source)
        return result

    monkeypatch.setattr(
        correct_extensions, "inspect_image_format", replace_after_inspection
    )

    assert correct_extensions.main([str(root), "--apply"]) == 1
    assert source.exists()
    assert not (root / "photo.png").exists()
    assert not action_log_path(root).exists()


def test_later_rename_blocks_extension_undo(tmp_path: Path, run_script) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "IMG_20200102_030405.jpg"
    Image.new("RGB", (2, 2), "blue").save(source, format="PNG")

    assert run_script("correct_extensions.py", root, "--apply").returncode == 0
    assert run_script("rename_media.py", root, "--apply").returncode == 0

    blocked = run_script("correct_extensions.py", root, "--undo", "--apply")

    assert blocked.returncode == 1
    assert "rename_media" in blocked.stderr
    assert run_script("rename_media.py", root, "--undo", "--apply").returncode == 0
    final = run_script("correct_extensions.py", root, "--undo", "--apply")
    assert final.returncode == 0, final.stdout + final.stderr
    assert source.exists()


def test_final_verification_rehashes_the_stable_target(tmp_path: Path) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "photo.jpg"
    Image.new("RGB", (2, 2), "blue").save(source, format="PNG")
    analysis = correct_extensions.analyze_corrections(root, load_config(root))

    correct_extensions.apply_correction_plan(root, analysis.plan)
    target = root / "photo.png"
    target.write_bytes(b"changed after apply")

    assert correct_extensions.verify_correction_plan(root, analysis.plan) == (
        analysis.plan[0],
    )


def test_final_verification_reports_a_missing_target(tmp_path: Path) -> None:
    root = tmp_path / "collection"
    root.mkdir()
    source = root / "photo.jpg"
    Image.new("RGB", (2, 2), "blue").save(source, format="PNG")
    analysis = correct_extensions.analyze_corrections(root, load_config(root))

    correct_extensions.apply_correction_plan(root, analysis.plan)
    (root / "photo.png").unlink()

    assert correct_extensions.verify_correction_plan(root, analysis.plan) == (
        analysis.plan[0],
    )


def test_canonical_extensions_round_trip_and_idempotence(tmp_path, run_script):
    cases = {
        "a.JPEG": ("JPEG", "a.jpg"),
        "b.jpe": ("JPEG", "b.jpg"),
        "c.jFiF": ("JPEG", "c.jpg"),
        "d.JPG": ("JPEG", "d.jpg"),
        "e.GIF": ("GIF", "e.gif"),
        "f.PnG": ("PNG", "f.png"),
        "g.heif": ("JPEG", "g.jpg"),
        "h.HEIC": ("GIF", "h.gif"),
    }
    for name, (fmt, _) in cases.items():
        Image.new("RGB", (4, 4), "red").save(tmp_path / name, fmt)
    log = action_log_path(tmp_path)

    def media():
        return {p.name: p.read_bytes() for p in tmp_path.iterdir() if p != log}

    original = media()
    preview = run_script("correct_extensions.py", tmp_path)
    assert preview.returncode == 0
    assert (
        "Would correct 2 media extension(s) and normalize 6 valid extension(s)."
        in preview.stdout
    )
    assert "would normalize extension" in preview.stdout
    assert media() == original and not log.exists()
    applied = run_script("correct_extensions.py", tmp_path, "--apply")
    assert applied.returncode == 0, applied.stdout + applied.stderr
    assert (
        "Corrected 2 media extension(s) and normalized 6 valid extension(s)."
        in applied.stdout
    )
    assert media() == {target: original[name] for name, (_, target) in cases.items()}
    history = log.read_bytes()
    again = run_script("correct_extensions.py", tmp_path, "--apply")
    assert again.returncode == 0 and "Already truthful: 8" in again.stdout
    assert log.read_bytes() == history
    undone = run_script("correct_extensions.py", tmp_path, "--undo", "--apply")
    assert undone.returncode == 0, undone.stdout + undone.stderr
    assert media() == original and log.read_bytes().startswith(history)


def test_preserve_configuration_keeps_case_and_allows_real_fixes(tmp_path, run_script):
    (tmp_path / ".pymo.toml").write_text(
        "version = 1\n[extension_correction]\npreserve_valid_extensions = true\n"
    )
    for name in ["a.JPEG", "b.JPG", "c.heic"]:
        Image.new("RGB", (3, 3)).save(tmp_path / name, "JPEG")
    result = run_script("correct_extensions.py", tmp_path, "--apply")
    assert result.returncode == 0, result.stdout + result.stderr
    assert (
        "Corrected 1 media extension(s) and normalized 0 valid extension(s)."
        in result.stdout
    )
    assert {"a.JPEG", "b.JPG", "c.jpg"} <= set(os.listdir(tmp_path))
    assert (
        run_script(
            "correct_extensions.py", tmp_path, "--undo", "--preserve-valid-extensions"
        ).returncode
        == 2
    )


def test_protected_names_require_matching_signature_and_complete_decode(
    tmp_path, monkeypatch
):
    jpeg = tmp_path / "mismatch.heic"
    Image.new("RGB", (4, 4)).save(jpeg, "JPEG")
    monkeypatch.setattr(correct_extensions, "inspect_image_format", lambda fd: "GIF")
    result = correct_extensions.analyze_corrections(tmp_path, load_config(tmp_path))
    assert result.uninspectable == 1 and not result.plan


def test_protected_bad_or_unrelated_content_stays_untouched(tmp_path, run_script):
    (tmp_path / "real.heic").write_bytes(b"\0\0\0\x18ftypheic\0\0\0\0mif1heic")
    (tmp_path / "text.heif").write_text("ordinary text")
    for suffix, fmt in [("heif", "PNG"), ("dng", "JPEG"), ("tif", "GIF")]:
        Image.new("RGB", (2, 2)).save(tmp_path / f"protected.{suffix}", fmt)
    make_truncated_image(tmp_path / "bad.heic", "JPEG")
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    result = run_script("correct_extensions.py", tmp_path, "--apply")
    assert result.returncode == 0
    assert (
        "Corrected 0 media extension(s) and normalized 0 valid extension(s)."
        in result.stdout
    )
    assert "could not be inspected conclusively" in result.stdout
    assert before == {p.name: p.read_bytes() for p in tmp_path.iterdir()}


def test_video_alias_requires_reviewed_family_and_obeys_opt_out(tmp_path, run_script):
    src = tmp_path / "stream.MTS"
    make_transport_stream(src)
    original = src.read_bytes()
    keep = run_script(
        "correct_extensions.py", tmp_path, "--preserve-valid-extensions", "--apply"
    )
    assert keep.returncode == 0 and src.read_bytes() == original
    result = run_script("correct_extensions.py", tmp_path, "--apply")
    assert result.returncode == 0, result.stdout + result.stderr
    assert (
        "Corrected 0 media extension(s) and normalized 1 valid extension(s)."
        in result.stdout
    )
    assert (tmp_path / "stream.ts").read_bytes() == original


def test_case_collision_never_adopts_an_independent_name(tmp_path, run_script):
    source, occupied = tmp_path / "photo.JPG", tmp_path / "photo.jpg"
    Image.new("RGB", (5, 4)).save(source, "JPEG")
    if occupied.exists():
        # The single-entry branch is exercised on case-insensitive volumes.
        assert correct_extensions.sole_suffix_spelling(source, occupied)
        assert not correct_extensions.sole_suffix_spelling(occupied, source)
        return
    os.link(source, occupied)
    before = occupied.read_bytes()
    result = run_script("correct_extensions.py", tmp_path, "--apply")
    assert result.returncode == 0, result.stdout + result.stderr
    assert occupied.read_bytes() == (tmp_path / "photo (1).jpg").read_bytes() == before
    assert not source.exists()
    assert (
        run_script("correct_extensions.py", tmp_path, "--undo", "--apply").returncode
        == 0
    )
    assert source.samefile(occupied)


def test_renamed_suffix_must_not_enter_ignored_scope(tmp_path):
    (tmp_path / ".pymo.toml").write_text('version = 1\n[ignore]\nfiles = ["*.jpg"]\n')
    source = tmp_path / "name.jpeg"
    Image.new("RGB", (4, 4)).save(source, "JPEG")
    assert correct_extensions.main([str(tmp_path), "--apply"]) == 1
    assert source.exists() and not action_log_path(tmp_path).exists()


def test_multiple_case_variants_reserve_distinct_targets(tmp_path, run_script):
    upper, mixed = tmp_path / "n.JPG", tmp_path / "n.Jpg"
    Image.new("RGB", (2, 2), "red").save(upper, "JPEG")
    if mixed.exists():
        # The filesystem cannot hold both names. Verify the single folded
        # entry still reserves the canonical spelling against a second alias.
        mixed = tmp_path / "n.jpeg"
    Image.new("RGB", (2, 2), "blue").save(mixed, "JPEG")
    expected = sorted([upper.read_bytes(), mixed.read_bytes()])
    result = run_script("correct_extensions.py", tmp_path, "--apply")
    assert result.returncode == 0, result.stdout + result.stderr
    assert {"n.jpg", "n (1).jpg"} <= set(os.listdir(tmp_path))
    assert sorted(p.read_bytes() for p in tmp_path.glob("*.jpg")) == expected
    assert (
        run_script("correct_extensions.py", tmp_path, "--undo", "--apply").returncode
        == 0
    )
    assert {upper.name, mixed.name} <= set(os.listdir(tmp_path))


def test_ambiguous_content_cannot_be_overridden_with_generic_mime(
    tmp_path, monkeypatch
):
    source = tmp_path / "input.heic"
    Image.new("RGB", (2, 2)).save(source, "JPEG")
    (tmp_path / ".pymo.toml").write_text(
        'version = 1\n[classification]\ngeneric_mime_types = ["image/png"]\n'
    )
    monkeypatch.setattr(
        correct_extensions.Classifier, "classify", lambda *_: ("picture", "image/png")
    )
    result = correct_extensions.analyze_corrections(tmp_path, load_config(tmp_path))
    assert not result.plan and result.uninspectable == 1
