"""Compare a streaming prototype with the exact FFmpeg framehash transcript."""

from __future__ import annotations

import hashlib
import os
import re
import selectors
import subprocess
import time
from collections import deque
from collections.abc import Callable
from threading import Event

from pymo.video_content import VideoInspectionError, _stream_command


def video_command(fd: int) -> list[str]:
    return [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-protocol_whitelist",
        "file,pipe",
        "-i",
        f"/dev/fd/{fd}",
        "-map",
        "0:v:0",
        "-an",
        "-sn",
        "-dn",
        "-vf",
        "settb=AVTB,setpts=PTS-STARTPTS,format=rgba",
        "-fps_mode",
        "passthrough",
        "-enc_time_base:v",
        "filter",
    ]


def lines(accept: Callable[[bytes], None]) -> Callable[[bytes], None]:
    pending = bytearray()

    def receive(data: bytes) -> None:
        pending.extend(data)
        while b"\n" in pending:
            row, _, remainder = pending.partition(b"\n")
            pending[:] = remainder
            if row.strip() and not row.startswith(b"#"):
                accept(bytes(row))
        if len(pending) > 4096 or (not data and pending):
            raise VideoInspectionError("invalid or incomplete timing line")

    return receive


def parse(row: bytes, *, reference: bool) -> tuple[bytes, bytes]:
    fields = [field.strip() for field in row.split(b",")]
    if (
        len(fields) != 6
        or fields[0] != b"0"
        or any(not re.fullmatch(rb"-?\d+", f) for f in fields[1:5])
        or not re.fullmatch(
            rb"[a-f0-9]{64}" if reference else rb"0x[a-f0-9]{8}", fields[5]
        )
    ):
        raise VideoInspectionError("unexpected frame record")
    return b",".join(fields[2:5]), fields[5]


def transcript(fd: int, size: int) -> tuple[tuple[bytes, bytes], ...]:
    """Keep only bounded reference metadata. Never buffer whole decoded clips."""
    rows: list[tuple[bytes, bytes]] = []

    def add(row: bytes) -> None:
        timing, digest = parse(row, reference=True)
        if len(rows) >= 20000 or int(timing.split(b",")[-1]) != size:
            raise VideoInspectionError("unsupported synthetic frame count or size")
        rows.append((timing, digest))

    receive = lines(add)
    os.lseek(fd, 0, os.SEEK_SET)
    _stream_command(
        [*video_command(fd), "-f", "framehash", "-hash", "sha256", "pipe:1"],
        receive,
        300,
        pass_fds=(fd,),
    )
    receive(b"")
    if not rows:
        raise VideoInspectionError("missing reference")
    return tuple(rows)


class Compare:
    """Both pipes must independently match the entire ordered reference."""

    def __init__(self, rows: tuple[tuple[bytes, bytes], ...], size: int) -> None:
        if size < 1 or not rows:
            raise VideoInspectionError("empty comparison")
        self.rows = rows
        self.size = size
        self.remaining = size
        self.frame = hashlib.sha256()
        self.aggregate = hashlib.sha256()
        self.frames = self.times = 0
        self.pending_times: deque[bytes] = deque()
        self.pending_hashes: deque[bytes] = deque()
        self.timing = lines(self.check_time)

    def check_time(self, row: bytes) -> None:
        timing, _ = parse(row, reference=False)
        if self.times >= len(self.rows) or timing != self.rows[self.times][0]:
            raise VideoInspectionError("frame timing or size differs")
        self.times += 1
        self.pending_times.append(timing)
        self.combine()

    def combine(self) -> None:
        if self.pending_times and self.pending_hashes:
            self.aggregate.update(
                self.pending_times.popleft()
                + b","
                + self.pending_hashes.popleft()
                + b"\n"
            )
        if max(len(self.pending_hashes), len(self.pending_times)) > 1024:
            raise VideoInspectionError("frame streams too far apart")

    def pixels(self, data: bytes) -> None:
        view = memoryview(data)
        while view:
            n = min(len(view), self.remaining)
            self.frame.update(view[:n])
            view = view[n:]
            self.remaining -= n
            if not self.remaining:
                digest = self.frame.hexdigest().encode("ascii")
                if self.frames >= len(self.rows) or digest != self.rows[self.frames][1]:
                    raise VideoInspectionError("frame SHA-256 differs")
                self.pending_hashes.append(digest)
                self.combine()
                self.frames += 1
                self.remaining = self.size
                self.frame = hashlib.sha256()

    def finish(self) -> tuple[str, int]:
        self.timing(b"")
        if (
            self.remaining != self.size
            or self.frames != self.times
            or self.frames != len(self.rows)
        ):
            raise VideoInspectionError("incomplete frame stream")
        return self.aggregate.hexdigest(), self.frames


def stream(
    command: list[str], fd: int, sink: Compare, cancel: Event, timeout: float
) -> None:
    """Drain both streams. Any unexpected diagnostic on the timing pipe fails."""
    deadline = time.monotonic() + timeout
    with (
        selectors.DefaultSelector() as selector,
        subprocess.Popen(
            command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, pass_fds=(fd,)
        ) as child,
    ):
        try:
            assert child.stdout is not None and child.stderr is not None
            selector.register(child.stdout, selectors.EVENT_READ, sink.pixels)
            selector.register(child.stderr, selectors.EVENT_READ, sink.timing)
            while selector.get_map():
                if cancel.is_set() or time.monotonic() >= deadline:
                    raise VideoInspectionError("benchmark interrupted or timed out")
                for key, _ in selector.select(0.1):
                    chunk = os.read(key.fd, 1024 * 1024)
                    if chunk:
                        key.data(chunk)
                    else:
                        selector.unregister(key.fd)
            while child.poll() is None:
                if cancel.is_set() or time.monotonic() >= deadline:
                    raise VideoInspectionError("prototype did not exit")
                try:
                    child.wait(0.05)
                except subprocess.TimeoutExpired:
                    continue
            if child.returncode:
                raise VideoInspectionError("prototype decode failed")
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()


def optimized(
    fd: int, rows: tuple[tuple[bytes, bytes], ...], size: int, cancel: Event
) -> tuple[str, int]:
    os.lseek(fd, 0, os.SEEK_SET)
    sink = Compare(rows, size)
    # One rawvideo encoder. CRC is discarded. Only packet timing and size matter.
    stream(
        [
            *video_command(fd),
            "-c:v",
            "rawvideo",
            "-f",
            "tee",
            "[f=rawvideo]pipe:1|[f=framecrc]pipe:2",
        ],
        fd,
        sink,
        cancel,
        300,
    )
    return sink.finish()
