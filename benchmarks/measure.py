"""Independent trials, using the installed reference as the correctness oracle."""

from __future__ import annotations

import hashlib
import json
import os
import resource
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from threading import Event

from pymo import video_content as vc
from pymo.duplicates.videos import VideoRecord, inspect_video
from pymo.file_safety import open_stable_file
from pymo.video import ProbeInfo

from .frames import optimized, transcript, video_command


@dataclass(frozen=True)
class Case:
    record: VideoRecord
    rows: tuple[tuple[bytes, bytes], ...]
    audio: tuple[str, int]
    expected: vc.DerivedFingerprint


def prepare(root: Path, path: Path) -> Case:
    record = inspect_video(root, path, "ffprobe")
    p = record.probe
    with open_stable_file(root, path, record.state, "reference") as fd:
        expected = vc.derive_fingerprint(fd, p, "ffmpeg", 300, reference=True)
        if vc.derive_fingerprint(fd, p, "ffmpeg", 300) != expected:
            raise vc.VideoInspectionError("production fingerprint differs")
        audio = vc.audio_pcm_signature(fd, "ffmpeg", p, 300)
        rows = transcript(fd, p.display_width * p.display_height * 4)
    return Case(record, rows, audio, expected)


def assemble(
    p: ProbeInfo, video: tuple[str, int], audio: tuple[str, int]
) -> vc.DerivedFingerprint:
    """Independent reconstruction checked against the actual production digest."""
    start = p.video_start_us
    offset = p.audio_start_us
    first = start if offset is None else min(start, offset)
    payload = dict(
        algorithm=vc.EXACT_PLAYBACK_ALGORITHM,
        display_width=p.display_width,
        display_height=p.display_height,
        video_start_us=start - first,
        audio_start_us=None if offset is None else offset - first,
        audio_sample_rate=p.audio_sample_rate,
        audio_channels=p.audio_channels,
        audio_layout=p.audio_layout,
        video_frames=video[1],
        video_sha256=video[0],
        audio_bytes=audio[1],
        audio_sha256=audio[0],
    )
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return vc.DerivedFingerprint(
        hashlib.sha256(encoded).hexdigest(), video[1], audio[1]
    )


def trial(
    root: Path, case: Case, prototype: bool, cancel: Event
) -> vc.DerivedFingerprint:
    def check() -> None:
        if cancel.is_set():
            raise vc.VideoInspectionError("batch cancelled")

    check()
    record = case.record
    with open_stable_file(root, record.path, record.state, "trial") as fd:
        if prototype:
            video = optimized(fd, case.rows, record.probe, cancel)
            audio = vc.audio_pcm_signature(fd, "ffmpeg", record.probe, 300, check)
            if audio != case.audio:
                raise vc.VideoInspectionError("audio differs")
            result = assemble(record.probe, video, audio)
        else:
            result = vc.derive_fingerprint(
                fd, record.probe, "ffmpeg", 300, check, reference=True
            )
    if result != case.expected:
        raise vc.VideoInspectionError("fingerprint differs")
    return result


def batch(
    root: Path, jobs: list[Case], prototype: bool, workers: int
) -> tuple[dict[str, object], list[vc.DerivedFingerprint]]:
    cancel = Event()
    before = os.times()
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        try:
            results = list(
                pool.map(lambda job: trial(root, job, prototype, cancel), jobs)
            )
        except BaseException:
            cancel.set()
            raise
    seconds = time.perf_counter() - start
    after = os.times()
    cpu = sum(after[:4]) - sum(before[:4])
    frames = sum(r.video_frames for r in results)
    return {
        "method": "stream" if prototype else "reference",
        "workers": workers,
        "jobs": len(results),
        "frames": frames,
        "seconds": seconds,
        "cpu_seconds": cpu,
        "frames_per_second": frames / seconds,
        "seconds_per_job": seconds / len(results),
        "self_maxrss": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "child_maxrss": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
    }, results


def controls(root: Path, case: Case) -> dict[str, float]:
    """Nested wall-time controls. Do not subtract these as additive stage costs."""
    record = case.record
    out: dict[str, float] = {}
    with open_stable_file(root, record.path, record.state, "controls") as fd:
        base = video_command(fd)
        for label, command in (
            ("decode", [*base[: base.index("-vf")], "-f", "null", "-"]),
            ("rgba", [*base, "-c:v", "rawvideo", "-f", "rawvideo", "pipe:1"]),
        ):
            os.lseek(fd, 0, os.SEEK_SET)
            start = time.perf_counter()
            vc._stream_command(command, lambda _: None, 300, pass_fds=(fd,))
            out[label] = time.perf_counter() - start
        start = time.perf_counter()
        reference = vc.video_frame_signature(fd, "ffmpeg", 300)
        out["framehash"] = time.perf_counter() - start
        start = time.perf_counter()
        streamed = optimized(fd, case.rows, record.probe, Event())
        out["stream"] = time.perf_counter() - start
        start = time.perf_counter()
        audio = vc.audio_pcm_signature(fd, "ffmpeg", record.probe, 300)
        out["audio"] = time.perf_counter() - start
        if (
            reference != streamed
            or audio != case.audio
            or assemble(record.probe, streamed, audio) != case.expected
        ):
            raise vc.VideoInspectionError("control differs")
        os.lseek(fd, 0, os.SEEK_SET)
        start = time.perf_counter()
        digest = hashlib.sha256()
        while data := os.read(fd, 1024 * 1024):
            digest.update(data)
        out["read_sha256"] = time.perf_counter() - start
        if digest.hexdigest() != record.byte_sha256:
            raise vc.VideoInspectionError("input differs")
    return out
