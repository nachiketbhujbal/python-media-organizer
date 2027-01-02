"""Production streaming checks independent of the bounded benchmark oracle."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

from benchmarks import fixtures
from pymo import video_content as vc
from pymo.cache import service as cache_service
from pymo.cache.status import inspect_cache_status
from pymo.duplicates import videos
from pymo.file_safety import FileChangedError, open_stable_file
from pymo.video import ProbeInfo, VideoInspectionError
from pymo.video_frames import FrameStream

native = pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
    reason="real FFmpeg and ffprobe required",
)
HEADER = b"#tb 0: 1/1000000\n#dimensions 0: 2x1\n"
ROW = b"0,0,0,41,8,0x12345678\n"


@pytest.mark.parametrize(
    "data",
    [
        ROW,
        HEADER + HEADER,
        HEADER.replace(b"2x1", b"1x2"),
        HEADER.replace(b"1/1000000", b"1/90000"),
        HEADER + ROW.replace(b",8,", b",12,"),
        HEADER + ROW + b"#tb 0: 1/1000000\n",
        HEADER + ROW.replace(b"0,0,0", b"1,0,0"),
        HEADER + ROW.replace(b",41,", b",N/A,"),
        HEADER + ROW.replace(b"0x12345678", b"garbage"),
        HEADER + b"#" + b"x" * 4096 + b"\n",
        HEADER + ROW + ROW,
        HEADER + ROW + b"0",
        HEADER,
    ],
)
def test_invalid_metadata_never_completes(data: bytes) -> None:
    frames = FrameStream(2, 1)
    frames.pixels(b"abcdefgh")
    with pytest.raises(VideoInspectionError):
        frames.timing(data)
        frames.finish()


@pytest.mark.parametrize("count", [0, 1, 7, 9, 16])
def test_short_or_extra_pixels_never_complete(count: int) -> None:
    frames = FrameStream(2, 1)
    frames.timing(HEADER + ROW)
    frames.pixels(bytes(count))
    with pytest.raises(VideoInspectionError):
        frames.finish()


def test_timing_backlog_is_bounded() -> None:
    with pytest.raises(VideoInspectionError, match="too far apart"):
        FrameStream(2, 1).timing(HEADER + ROW * 1025)


def test_long_stream_has_no_transcript_or_frame_count_limit() -> None:
    frames = FrameStream(2, 1)
    frames.timing(HEADER)
    expected = hashlib.sha256()
    for i in range(20001):
        data = i.to_bytes(8, "big")
        if i % 2:
            frames.pixels(data)
        frames.timing(f"0,{i},{i},1,8,0x00000000\n".encode())
        if not i % 2:
            frames.pixels(data[:1])
            frames.pixels(data[1:])
        expected.update(f"{i},1,8,{hashlib.sha256(data).hexdigest()}\n".encode())
    assert frames.finish() == (expected.hexdigest(), 20001)


def test_closed_pipes_do_not_disable_deadline() -> None:
    code = "import os,time; os.close(1); os.close(2); time.sleep(15)"
    start = time.monotonic()
    with pytest.raises(VideoInspectionError, match="safety limit"):
        vc._stream_command([sys.executable, "-c", code], lambda _: None, 0.2)
    assert time.monotonic() - start < 10


def test_interrupt_during_stream_reaps_child(monkeypatch: pytest.MonkeyPatch) -> None:
    launched = []
    popen = subprocess.Popen

    def capture(*args, **kwargs):
        child = popen(*args, **kwargs)
        launched.append(child)
        return child

    def interrupt() -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(subprocess, "Popen", capture)
    code = "import os,time; os.write(1,b'x'); time.sleep(15)"
    frames = FrameStream(2, 1)
    with pytest.raises(KeyboardInterrupt):
        vc._stream_command(
            [sys.executable, "-c", code],
            frames.pixels,
            5,
            interrupt,
            timing=frames.timing,
        )
    assert len(launched) == 1 and launched[0].returncode is not None


@pytest.mark.parametrize(
    "diagnostic,status,partial,allow",
    [
        ("Requested output format 'tee' is not known", 1, False, True),
        ("Requested output format 'tee' is not known", 1, True, False),
        ("decoder failure", 1, False, False),
        (
            "decoder failure\nRequested output format 'tee' is not known",
            1,
            False,
            False,
        ),
        ("decoder failure", 0, True, False),
        ("decoder failure", 0, False, False),
    ],
)
def test_only_missing_muxer_before_output_can_fall_back(
    diagnostic: str, status: int, partial: bool, allow: bool
) -> None:
    code = f"import os; os.write(2,{diagnostic.encode()!r}); os.write(1,b'x'*{int(partial)}); raise SystemExit({status})"
    frames = FrameStream(2, 1)
    with pytest.raises(VideoInspectionError) as failure:
        vc._stream_command(
            [sys.executable, "-c", code], frames.pixels, 5, timing=frames.timing
        )
    assert isinstance(failure.value, vc._UnavailableMuxer) is allow


def test_fallback_shares_deadline_and_input(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = []

    def stream(
        command, consume_stdout, timeout, progress_callback, pass_fds, *, timing=None
    ):
        calls.append((pass_fds, timeout))
        if timing:
            raise vc._UnavailableMuxer("missing")
        assert "framehash" in command
        consume_stdout(b"0,0,0,1,8," + b"a" * 64 + b"\n")

    path = tmp_path / "input"
    path.write_bytes(b"data")
    probe = ProbeInfo(2, 1, 1, 0, None, None, None, None, False)
    monkeypatch.setattr(vc, "_stream_command", stream)
    with path.open("rb") as handle:
        fd = handle.fileno()
        assert vc.derive_fingerprint(fd, probe, "ffmpeg", 10).video_frames == 1
        assert [fds for fds, _ in calls] == [(fd,), (fd,)]
        assert 0 < calls[1][1] <= 10


@native
def test_real_long_clip_matches_reference_without_fallback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = fixtures.generate(
        tmp_path / "long.mkv",
        [
            *fixtures.source("s=32x24:r=120"),
            "-frames:v",
            "20001",
            "-c:v",
            "ffv1",
        ],
    )
    record = videos.inspect_video(tmp_path, path, "ffprobe")
    with open_stable_file(tmp_path, path, record.state, "test") as fd:
        expected = vc.derive_fingerprint(fd, record.probe, "ffmpeg", 90, reference=True)
        assert expected.video_frames == 20001

        def forbid(*args, **kwargs):
            pytest.fail("unexpected reference fallback")

        monkeypatch.setattr(vc, "video_frame_signature", forbid)
        assert vc.derive_fingerprint(fd, record.probe, "ffmpeg", 90) == expected


@native
def test_reference_cache_reusable_and_stream_refresh_matches(tmp_path: Path) -> None:
    path = fixtures.short(tmp_path / "small.mkv", 440)
    record = videos.inspect_video(tmp_path, path, "ffprobe")
    with open_stable_file(tmp_path, path, record.state, "test") as fd:
        expected = vc.derive_fingerprint(fd, record.probe, "ffmpeg", 30, reference=True)
        current = vc.derive_fingerprint(fd, record.probe, "ffmpeg", 30)
    database = tmp_path / ".pymo.sqlite3"
    runtime = vc.ffmpeg_version("ffmpeg")
    assert vc.EXACT_PLAYBACK_ALGORITHM == "exact-playback-v2"
    assert videos.FINGERPRINT_ALGORITHM != vc.EXACT_PLAYBACK_ALGORITHM
    videos.save_cached_fingerprints(
        tmp_path, database, runtime, {record.byte_sha256: expected}
    )
    assert videos.load_cached_fingerprints(tmp_path, database, runtime) == {
        record.byte_sha256: current
    }
    assert videos.load_cached_fingerprints(tmp_path, database, runtime + "-other") == {}


@native
def test_changing_input_detected_at_real_stream_boundary(tmp_path: Path) -> None:
    path = fixtures.short(tmp_path / "input.mkv", 440)
    record = videos.inspect_video(tmp_path, path, "ffprobe")
    changed = False

    def replace() -> None:
        nonlocal changed
        if not changed:
            path.rename(tmp_path / "prior.mkv")
            path.write_bytes(b"another file")
            changed = True

    with (
        pytest.raises(FileChangedError),
        open_stable_file(tmp_path, path, record.state, "test") as fd,
    ):
        vc.derive_fingerprint(fd, record.probe, "ffmpeg", 30, replace)
    assert changed


@native
def test_decodable_prefix_and_old_cache_cannot_authorize_a_move(
    tmp_path: Path, run_script
) -> None:
    path = fixtures.generate(
        tmp_path / "original.mkv",
        [
            *fixtures.source("s=128x72:r=30:d=2"),
            "-c:v",
            "ffv1",
        ],
    )
    vids = tmp_path / "vids"
    vids.mkdir()
    broken = vids / "cut.mkv"
    broken.write_bytes(path.read_bytes()[: path.stat().st_size * 2 // 3])
    second = vids / "second.mkv"
    shutil.copyfile(broken, second)
    record = videos.inspect_video(tmp_path, broken, "ffprobe")
    with open_stable_file(tmp_path, broken, record.state, "test") as fd:
        for reference in (True, False):
            with pytest.raises(VideoInspectionError):
                vc.derive_fingerprint(
                    fd, record.probe, "ffmpeg", 30, reference=reference
                )

    database = tmp_path / ".pymo.sqlite3"
    runtime = vc.ffmpeg_version("ffmpeg")
    old = cache_service.DerivedEvidence(
        file_sha256=record.byte_sha256,
        evidence_type=cache_service.LEGACY_VIDEO_EVIDENCE_TYPE,
        algorithm="exact-playback-v2",
        runtime=runtime,
        payload_json=json.dumps(
            {"digest": "a" * 64, "video_frames": 40, "audio_bytes": 0}
        ),
    )
    cache_service.publish_cache_update(
        database,
        lambda connection: cache_service.upsert_derived_evidence(connection, [old]),
    )
    assert videos.load_cached_fingerprints(tmp_path, database, runtime) == {}
    report, status = inspect_cache_status(
        tmp_path, database, location="collection-local"
    )
    assert (
        status == 0
        and report["cache"]["evidence_compatibility"]["stale_algorithm"] == 1
    )
    run = run_script("find_video_duplicates.py", tmp_path, "--apply", "--summary")
    assert run.returncode == 0, run.stdout + run.stderr
    assert "Skipped 2 file(s)" in run.stdout
    assert "cut.mkv" not in run.stdout + run.stderr
    assert not (tmp_path / "dups").exists()
    assert not list(tmp_path.glob("*-actions-log.jsonl"))
    assert broken.read_bytes() == second.read_bytes()
    assert videos.load_cached_fingerprints(tmp_path, database, runtime) == {}
    assert old in cache_service.read_coordinated_cache(database).evidence


@pytest.mark.parametrize(
    "row", [b"0,0,0,1,4,x\n", b"x" * 4097, b"0,0,0,1,4," + b"0" * 64]
)
def test_malformed_reference_fails_closed(
    row: bytes, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        vc, "_stream_command", lambda command, consume, *args, **kwargs: consume(row)
    )
    with Path(__file__).open("rb") as fd, pytest.raises(VideoInspectionError):
        vc.video_frame_signature(fd.fileno(), "ffmpeg", 10)
