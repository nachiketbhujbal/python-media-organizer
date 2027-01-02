"""Compare production streaming with the exact FFmpeg framehash transcript."""

from __future__ import annotations

import os
import re
from collections.abc import Callable
from threading import Event

from pymo.video import ProbeInfo
from pymo.video_content import VideoInspectionError, _stream_command, _stream_frames
from pymo.video_frames import FrameStream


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


def parse(row: bytes) -> tuple[bytes, bytes]:
    fields = [field.strip() for field in row.split(b",")]
    if (
        len(fields) != 6
        or fields[0] != b"0"
        or any(not re.fullmatch(rb"-?\d+", f) for f in fields[1:5])
        or not re.fullmatch(rb"[a-f0-9]{64}", fields[5])
    ):
        raise VideoInspectionError("unexpected frame record")
    return b",".join(fields[2:5]), fields[5]


def transcript(fd: int, size: int) -> tuple[tuple[bytes, bytes], ...]:
    """Keep only bounded reference metadata. Never buffer whole decoded clips."""
    rows: list[tuple[bytes, bytes]] = []

    def add(row: bytes) -> None:
        timing, digest = parse(row)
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


class Compare(FrameStream):
    """Check each production record against the independent framehash transcript."""

    def __init__(
        self, rows: tuple[tuple[bytes, bytes], ...], width: int, height: int
    ) -> None:
        super().__init__(width, height)
        self.rows = rows

    def _accept(self, timing: bytes, digest: bytes) -> None:
        if self.count >= len(self.rows) or (timing, digest) != self.rows[self.count]:
            raise VideoInspectionError("frame timing, size or SHA-256 differs")
        super()._accept(timing, digest)

    def finish(self) -> tuple[str, int]:
        value = super().finish()
        if self.count != len(self.rows):
            raise VideoInspectionError("missing frames")
        return value


def optimized(
    fd: int, rows: tuple[tuple[bytes, bytes], ...], probe: ProbeInfo, cancel: Event
) -> tuple[str, int]:
    def check() -> None:
        if cancel.is_set():
            raise VideoInspectionError("batch cancelled")

    check()
    sink = Compare(rows, probe.display_width, probe.display_height)
    return _stream_frames(fd, "ffmpeg", sink, 300, check)
