from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from uuid import UUID

import pytest
from PIL import Image, PngImagePlugin

from pymo import __version__, analysis
from pymo.config import load_config


def run(root: Path, *options: str, status: int = 0):
    p = subprocess.run(
        [
            sys.executable,
            "-m",
            "pymo",
            "--visibility",
            "full",
            "analyze",
            str(root),
            "--json",
            *options,
        ],
        capture_output=True,
        text=True,
        timeout=45,
    )
    assert p.returncode == status, p.stderr
    assert str(root) not in p.stdout + p.stderr
    if status == 2:
        assert not p.stdout
        return None
    value = json.loads(p.stdout)
    assert str(UUID(value["analysis_id"])) == value["analysis_id"]
    assert value["report_type"] == "collection-analysis"
    assert value["schema_version"] == 1
    assert value["tool_version"] == __version__
    assert datetime.fromisoformat(value["started_at"]) <= datetime.fromisoformat(
        value["completed_at"]
    )
    assert value["elapsed_seconds"] >= 0
    assert "sensitive" not in p.stdout + p.stderr
    return value


def test_mixed_unorganized_aggregate(tmp_path):
    child = tmp_path / "sensitive"
    child.mkdir()
    img = Image.new("RGB", (8, 6), "green")
    a = tmp_path / "a.png"
    b = child / "b.png"
    meta = PngImagePlugin.PngInfo()
    meta.add_text("title", "a longer version")
    img.save(a, pnginfo=meta)
    img.save(b)
    shutil.copyfile(a, child / "copy.png")
    shutil.copyfile(b, tmp_path / "extra.png")
    review = tmp_path / "dups"
    review.mkdir()
    shutil.copyfile(a, review / "review.png")
    (tmp_path / ".DS_Store").write_bytes(b"ignore")
    (tmp_path / ".pymo.sqlite3").write_bytes(b"no cache reads")

    def snapshot():
        # A read can change atime. Check data, identity and mutation timestamps.
        return {
            p: (
                p.stat().st_ino,
                p.stat().st_mtime_ns,
                p.stat().st_ctime_ns,
                p.read_bytes() if p.is_file() else None,
            )
            for p in tmp_path.rglob("*")
        }

    before = snapshot()
    r = run(tmp_path, "--full")
    assert r["status"] == "complete"
    assert r["scope"] == dict(
        custom_config=False,
        ignored_entry_points=1,
        tool_state_entries=1,
        review_excluded_from_duplicates={"files": 1, "bytes": a.stat().st_size},
    )
    assert r["inventory"]["directories"] == 2
    assert r["inventory"]["files"] == 5
    assert r["duplicates"]["byte_identical"]["picture"] == dict(
        files=2, bytes=a.stat().st_size + b.stat().st_size
    )
    assert r["duplicates"]["content_only"]["picture"] == dict(
        files=1, bytes=b.stat().st_size
    )
    assert before == snapshot()


@pytest.mark.parametrize("mode", ["inventory", "bytes", "full"])
def test_kinds_and_missing_vs_zero(tmp_path, monkeypatch, mode):
    for kind in ("audio", "other", "unknown", "video", "picture"):
        for i in range(2):
            (tmp_path / f"{kind}-{i}").write_bytes(b"identical")

    def classify(self, path, descriptor):
        assert os.fstat(descriptor).st_ino == path.stat().st_ino
        k = path.name.split("-")[0]
        return (k if k in ("picture", "video") else "other"), {
            "audio": "audio/wav",
            "unknown": "unknown",
        }.get(k, "text/plain")

    monkeypatch.setattr(analysis.Classifier, "classify", classify)
    monkeypatch.setattr(
        analysis,
        "resolve_executable",
        lambda *a: pytest.fail("single distinct version"),
    )
    if mode == "inventory":
        monkeypatch.setattr(
            analysis, "sha256_descriptor", lambda *a: pytest.fail("inventory hashes")
        )
    r = analysis.analyze(tmp_path, load_config(tmp_path), mode)
    assert r["inventory"]["files"] == 10
    assert all(x == dict(files=2, bytes=18) for x in r["inventory"]["kinds"].values())
    exact = r["duplicates"]["byte_identical"]
    assert (exact is None) == (mode == "inventory")
    if exact:
        assert len(exact) == 5 and all(
            x == dict(files=1, bytes=9) for x in exact.values()
        )
    variants = r["duplicates"]["content_only"]
    assert (variants is None) == (mode != "full")
    if variants:
        assert set(variants) == {"picture", "video"}
        assert all(x == dict(files=0, bytes=0) for x in variants.values())


def test_omissions_are_visible(tmp_path):
    (tmp_path / "sensitive").symlink_to(tmp_path)
    (tmp_path / "notes").write_bytes(b"details")
    os.mkfifo(tmp_path / "pipe")
    value = run(tmp_path, "--inventory-only", status=1)
    assert value["status"] == "partial"
    assert value["issues"] == {"symbolic_links": 1, "non_regular": 1}
    assert not value["inventory"]["complete"]
    assert value["inventory"]["files"] == 1
    assert value["duplicates"]["byte_identical"] is None


def test_animated_png_remains_unassessed(tmp_path):
    for i in (1, 2):
        im = Image.new("RGB", (3, i))
        im.save(
            tmp_path / f"{i}.png",
            save_all=True,
            append_images=[Image.new("RGB", (3, i), "red")],
        )
    value = run(tmp_path, "--full", status=1)
    assert value["inventory"]["complete"]
    assert value["duplicates"]["unassessed_versions"] == {"picture_uninspectable": 2}


def test_gif_content_and_byte_extras_stay_separate(tmp_path):
    for i in range(3):
        Image.new("RGB", (3, 4), "blue").save(
            tmp_path / f"{i}.gif",
            save_all=True,
            append_images=[Image.new("RGB", (3, 4), "red")],
            comment=b"note" if i == 2 else b"",
        )
    result = run(tmp_path, "--full")
    assert result["status"] == "complete"
    assert result["duplicates"]["byte_identical"]["picture"]["files"] == 1
    assert result["duplicates"]["content_only"]["picture"]["files"] == 1


def test_unstable_byte_and_late_changes(tmp_path, monkeypatch):
    a = tmp_path / "first"
    b = tmp_path / "second"
    a.write_bytes(b"original")
    b.write_bytes(b"original")
    real = analysis.sha256_descriptor

    def swap(fd):
        result = real(fd)
        if os.fstat(fd).st_ino == b.stat().st_ino:
            a.write_bytes(b"changed")
            b.write_bytes(b"changed")
        return result

    monkeypatch.setattr(analysis, "sha256_descriptor", swap)
    report = analysis.analyze(tmp_path, load_config(tmp_path), "bytes")
    assert report["inventory"]["files"] == 0
    assert report["issues"]["changed_entries"] == 2
    assert report["status"] == "partial"


def test_bad_setup_fails_before_output(tmp_path):
    run(tmp_path / "missing", status=2)
    link = tmp_path / "alias"
    link.symlink_to(tmp_path)
    run(link, status=2)
    log = tmp_path / "new.log"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pymo",
            "--log-file",
            str(log),
            "analyze",
            str(tmp_path),
        ],
        capture_output=True,
    )
    assert result.returncode == 2 and not log.exists()


@pytest.mark.skipif(
    not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="FFmpeg required"
)
def test_exact_playback_metadata_variant(tmp_path):
    a = tmp_path / "source.mp4"
    b = tmp_path / "variant.mp4"

    def create(*args):
        subprocess.run(["ffmpeg", "-v", "error", *args], check=True, timeout=30)

    create(
        "-f", "lavfi", "-i", "testsrc2=size=64x48:rate=5:duration=1", "-c:v", "mpeg4", a
    )
    create(
        "-i",
        a,
        "-map",
        "0",
        "-c",
        "copy",
        "-metadata",
        "title=additional information",
        b,
    )
    assert a.read_bytes() != b.read_bytes()
    shutil.copyfile(a, tmp_path / "same.mp4")
    r = run(tmp_path, "--full")
    assert r["duplicates"]["byte_identical"]["video"] == dict(
        files=1, bytes=a.stat().st_size
    )
    assert r["duplicates"]["content_only"]["video"] == dict(
        files=1, bytes=min(a.stat().st_size, b.stat().st_size)
    )


def test_review_spelling_uses_volume_identity(tmp_path):
    review = tmp_path / "DUPS"
    review.mkdir()
    (review / "a.txt").write_bytes(b"example")
    (tmp_path / "b.txt").write_bytes(b"example")
    same = (tmp_path / "dups").exists()
    r = run(tmp_path)
    assert r["scope"]["review_excluded_from_duplicates"]["files"] == int(same)
    assert r["duplicates"]["byte_identical"]["other"]["files"] == int(not same)


def test_review_replacement_blocks_report(tmp_path, monkeypatch):
    root = tmp_path / "collection"
    review = root / "dups"
    review.mkdir(parents=True)
    actual = analysis._read

    def replace(*args):
        rows = actual(*args)
        review.rename(tmp_path / "moved")
        review.mkdir()
        return rows

    monkeypatch.setattr(analysis, "_read", replace)
    with pytest.raises(analysis.FileChangedError):
        analysis.analyze(root, load_config(root), "bytes")
