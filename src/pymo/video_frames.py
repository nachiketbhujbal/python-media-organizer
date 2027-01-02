"""Bounded exact-playback assembly from independent rawvideo and timing pipes."""

from __future__ import annotations

import hashlib
import re
from collections import deque

from pymo.video import VideoInspectionError


class FrameStream:
    """Join two ordered outputs from the same encoder without buffering frames."""

    def __init__(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0:
            raise VideoInspectionError("invalid decoded dimensions")
        self._dimensions_text = f"{width}x{height}".encode("ascii")
        self.size = width * height * 4
        self.remaining = self.size
        self.frame = hashlib.sha256()
        self.aggregate = hashlib.sha256()
        self.count = 0
        self._times: deque[bytes] = deque()
        self._hashes: deque[bytes] = deque()
        self._line = bytearray()
        self._time_base = False
        self._dimensions = False
        self._started = False

    def pixels(self, data: bytes) -> None:
        view = memoryview(data)
        while view:
            n = min(self.remaining, len(view))
            self.frame.update(view[:n])
            self.remaining -= n
            view = view[n:]
            if not self.remaining:
                self._hashes.append(self.frame.hexdigest().encode("ascii"))
                self._pair()
                self.remaining = self.size
                self.frame = hashlib.sha256()

    def timing(self, data: bytes) -> None:
        # Both an unusually long line and an unbounded lead on either pipe
        # are protocol failures. Neither limit depends on total clip length.
        parts = data.split(b"\n")
        for part in parts[:-1]:
            self._extend(part)
            self._record(bytes(self._line).strip())
            self._line.clear()
        self._extend(parts[-1])

    def _extend(self, data: bytes) -> None:
        if len(self._line) + len(data) > 4096:
            raise VideoInspectionError("oversized frame timing record")
        self._line.extend(data)

    def _record(self, row: bytes) -> None:
        if row.startswith(b"#"):
            if self._started:
                raise VideoInspectionError("unexpected frame timing header")
            if row.startswith(b"#tb "):
                if self._time_base or not re.fullmatch(rb"#tb 0:\s*1/1000000", row):
                    raise VideoInspectionError("unexpected frame time base")
                self._time_base = True
            elif row.startswith(b"#dimensions "):
                match = row.startswith(b"#dimensions 0:")
                if (
                    self._dimensions
                    or not match
                    or row.split(b":", 1)[1].strip() != self._dimensions_text
                ):
                    raise VideoInspectionError("unexpected decoded frame size")
                self._dimensions = True
            return
        self._started = True
        if not self._time_base or not self._dimensions:
            raise VideoInspectionError("missing frame timing header")
        # framecrc only supplies the packet boundary and timing. Its checksum
        # is deliberately excluded from the exact-playback-v2 transcript.
        fields = [field.strip() for field in row.split(b",")]
        if (
            len(fields) != 6
            or fields[0] != b"0"
            or any(not re.fullmatch(rb"-?\d+", field) for field in fields[1:3])
            or not re.fullmatch(rb"\d+", fields[3])
            or fields[4] != str(self.size).encode("ascii")
            or not re.fullmatch(rb"0x[0-9a-f]{8}", fields[5])
        ):
            raise VideoInspectionError("unexpected frame timing record")
        self._times.append(b",".join(fields[2:5]))
        self._pair()

    def _pair(self) -> None:
        if self._hashes and self._times:
            self._accept(self._times.popleft(), self._hashes.popleft())
        if len(self._times) > 1024 or len(self._hashes) > 1024:
            raise VideoInspectionError("decoded frame streams too far apart")

    def _accept(self, timing: bytes, digest: bytes) -> None:
        self.aggregate.update(timing + b"," + digest + b"\n")
        self.count += 1

    def finish(self) -> tuple[str, int]:
        if self._line or self.remaining != self.size or self._times or self._hashes:
            raise VideoInspectionError("incomplete decoded frame stream")
        if not self.count:
            raise VideoInspectionError("FFmpeg decoded no video frames")
        return self.aggregate.hexdigest(), self.count
