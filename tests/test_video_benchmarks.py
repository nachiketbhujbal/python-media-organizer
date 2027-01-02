from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from threading import Event

import pytest

from benchmarks import __main__ as runner
from benchmarks import fixtures, frames, measure, packets
from benchmarks.__main__ import main
from benchmarks.checks import smoke
from pymo import video_content
from pymo.file_safety import FileChangedError
from pymo.video_content import VideoInspectionError

native = pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
    reason="requires native video tools",
)


def sink() -> frames.Compare:
    compare = frames.Compare(
        ((b"0,41,4", hashlib.sha256(b"abcd").hexdigest().encode()),), 1, 1
    )
    compare.timing(b"#tb 0: 1/1000000\n#dimensions 0: 1x1\n")
    return compare


def test_pipes_are_independent_and_chunk_boundaries_do_not_matter() -> None:
    compare = sink()
    compare.pixels(b"ab")
    compare.timing(b"# header\n0,0,0,")
    compare.timing(b"41,4,0xdeadbeef\n")
    compare.pixels(b"cd")
    digest = hashlib.sha256(
        b"0,41,4," + hashlib.sha256(b"abcd").hexdigest().encode() + b"\n"
    )
    assert compare.finish() == (digest.hexdigest(), 1)


@pytest.mark.parametrize(
    "row",
    [
        b"0,0,1,41,4,0x12345678\n",
        b"0,0,0,42,4,0x12345678\n",
        b"0,0,0,41,3,0x12345678\n",
        b"0,0,0,41,4,0x12345678",
        b"0,0,0,41,4,0x12345678\n" * 2,
        b"error\n",
        b"",
        b"x" * 4097,
    ],
)
def test_timing_differences_and_extra_or_missing_records_fail(row: bytes) -> None:
    compare = sink()
    compare.pixels(b"abcd")
    with pytest.raises(VideoInspectionError):
        compare.timing(row)
        compare.finish()


@pytest.mark.parametrize("pixels", [b"", b"abc", b"abce", b"abcdx", b"abcdabcd"])
def test_reject_partial_extra_or_changed_frames(pixels: bytes) -> None:
    compare = sink()
    compare.timing(b"0,0,0,41,4,0x12345678\n")
    with pytest.raises(VideoInspectionError):
        compare.pixels(pixels)
        compare.finish()


@pytest.mark.parametrize("mode", ["cancel", "timeout", "error"])
def test_process_is_reaped(mode: str, monkeypatch: pytest.MonkeyPatch) -> None:
    children = []
    launch = subprocess.Popen

    def track(*args, **kwargs):
        child = launch(*args, **kwargs)
        children.append(child)
        return child

    monkeypatch.setattr(video_content.subprocess, "Popen", track)
    event = Event()
    if mode == "cancel":
        event.set()
    code = "raise SystemExit(2)" if mode == "error" else "import time; time.sleep(30)"
    with Path(__file__).open("rb") as handle, pytest.raises(VideoInspectionError):

        def cancel() -> None:
            if event.is_set():
                raise VideoInspectionError("cancel")

        target = sink()
        video_content._stream_command(
            [sys.executable, "-c", code],
            target.pixels,
            0 if mode == "timeout" else 5,
            cancel,
            (handle.fileno(),),
            timing=target.timing,
        )
    assert len(children) == 1 and children[0].returncode is not None


def test_only_synthetic_suites_and_explicit_execution(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "argv", ["benchmarks"])
    assert main() == 0
    assert "Preview only" in capsys.readouterr().out
    monkeypatch.setattr(sys, "argv", ["benchmarks", "--apply", "collection"])
    with pytest.raises(SystemExit, match="2"):
        main()


@native
def test_real_cache_and_decision_parity(tmp_path: Path) -> None:
    report = smoke(tmp_path)
    assert report["groups"] == 1 and report["moves"] == 2
    assert str(tmp_path) not in json.dumps(report)
    assert not (tmp_path / "dups").exists()
    assert not list(tmp_path.glob("*-actions-log.jsonl"))


@native
def test_changed_file_refused_and_recovery(tmp_path: Path) -> None:
    path = fixtures.short(tmp_path / "short.mkv", 440)
    case = measure.prepare(tmp_path, path)
    path.rename(tmp_path / "old.mkv")
    shutil.copyfile(tmp_path / "old.mkv", path)
    for prototype in (True, False):
        with pytest.raises(FileChangedError):
            measure.trial(tmp_path, case, prototype, Event())
    fresh = measure.prepare(tmp_path, path)
    assert measure.trial(tmp_path, fresh, True, Event()) == case.expected


@native
def test_truncation_and_corruption(tmp_path: Path) -> None:
    path = fixtures.short(tmp_path / "short.mkv", 440)
    expected = measure.prepare(tmp_path, path)
    for content in (path.read_bytes()[:32], b"corrupt"):
        damaged = tmp_path / f"{len(content)}.mkv"
        damaged.write_bytes(content)
        with pytest.raises(VideoInspectionError):
            measure.prepare(tmp_path, damaged)
        with damaged.open("rb") as handle:
            with pytest.raises(VideoInspectionError):
                frames.optimized(
                    handle.fileno(), expected.rows, expected.record.probe, Event()
                )


@native
def test_known_packet_matches_without_decoding(tmp_path: Path) -> None:
    rows = packets.control(tmp_path, repeats=2)
    assert len(rows) == 3
    assert all(
        set(row) == {"read", "hashlib", "packet_copy", "framehash"} for row in rows
    )


def test_multiple_frames_before_timing_output() -> None:
    values = [b"abcd", b"efgh", b"ijkl"]
    rows = tuple(
        (f"{i},1,4".encode(), hashlib.sha256(value).hexdigest().encode())
        for i, value in enumerate(values)
    )
    compare = frames.Compare(rows, 1, 1)
    compare.timing(b"#tb 0: 1/1000000\n#dimensions 0: 1x1\n")
    compare.pixels(b"abcdefg")
    compare.pixels(b"hijkl")
    for timing, _ in rows:
        compare.timing(b"0,0," + timing + b",0x00000000\n")
    assert compare.finish() == (
        hashlib.sha256(b"".join(t + b"," + h + b"\n" for t, h in rows)).hexdigest(),
        3,
    )


def test_limit_unpaired_frames() -> None:
    compare = frames.Compare(sink().rows * 1025, 1, 1)
    with pytest.raises(VideoInspectionError, match="far apart"):
        compare.pixels(b"abcd" * 1025)


@pytest.mark.parametrize(
    "failure,status", [(VideoInspectionError, 1), (KeyboardInterrupt, 130)]
)
def test_failed_or_interrupted_suite_publishes_nothing(
    failure: type[BaseException],
    status: int,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    roots: list[Path] = []

    def abort(root: Path, suite: str) -> None:
        roots.append(root)
        raise failure("private detail")

    monkeypatch.setattr(runner, "experiment", abort)
    monkeypatch.setattr(sys, "argv", ["benchmarks", "--apply"])
    assert main() == status
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "private detail" not in captured.err
    assert len(roots) == 1 and not roots[0].exists()


@native
def test_high_depth_source_does_not_enter_either_trial(tmp_path: Path) -> None:
    path = fixtures.generate(
        tmp_path / "depth.mkv",
        [
            *fixtures.source("s=96x64:r=8:d=1"),
            "-c:v",
            "ffv1",
            "-pix_fmt",
            "yuv420p10le",
        ],
    )
    with pytest.raises(VideoInspectionError, match="high-bit-depth"):
        measure.prepare(tmp_path, path)


def test_schedule_keeps_equal_jobs_and_varies_order(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def fake(root: Path, jobs: list[measure.Case], prototype: bool, workers: int):
        return {"method": prototype, "workers": workers}, []

    monkeypatch.setattr(runner, "batch", fake)
    rows = runner.sweep(tmp_path, [], 3, (1, 2, 3, 4, 6, 8))
    orders = [
        [(row["method"], row["workers"]) for row in rows if row["round"] == i]
        for i in (1, 2, 3)
    ]
    expected = {(method, n) for n in (1, 2, 3, 4, 6, 8) for method in (False, True)}
    assert len(rows) == 36
    assert all(set(order) == expected for order in orders)
    assert len({tuple(order) for order in orders}) == 3
