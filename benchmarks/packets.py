"""No decoder, pixel conversion or codec. Repeat a known synthetic RGBA packet."""

from __future__ import annotations

import hashlib
import os
import time
from pathlib import Path

from pymo.file_safety import FileState, open_stable_file
from pymo.video_content import VideoInspectionError, _stream_command

from .frames import lines, parse


def control(root: Path, *, repeats: int = 120) -> list[dict[str, float]]:
    path = root / "packet.rgba"
    size = 1920 * 1080 * 4
    packet = bytes(range(256)) * (size // 256)
    expected = hashlib.sha256(packet).hexdigest().encode("ascii")
    with path.open("xb") as output:
        output.write(packet)
    state = FileState.capture(path)
    rows = []
    with open_stable_file(root, path, state, "packet control") as fd:
        for index in range(3):
            row = {}
            order = ["read", "hashlib", "packet_copy", "framehash"]
            for label in order[index:] + order[:index]:
                start = time.perf_counter()
                if label in ("read", "hashlib"):
                    for _ in range(repeats):
                        data = os.pread(fd, size, 0)
                        if len(data) != size or (
                            label == "hashlib"
                            and hashlib.sha256(data).hexdigest().encode("ascii")
                            != expected
                        ):
                            raise VideoInspectionError("packet read or SHA-256 differs")
                else:
                    native(fd, size, repeats, expected, label == "framehash")
                row[label] = time.perf_counter() - start
            rows.append(row)
    return rows


def native(fd: int, size: int, repeats: int, expected: bytes, hashing: bool) -> None:
    count = 0

    def verify(line: bytes) -> None:
        nonlocal count
        timing, digest = parse(line, reference=True)
        if digest != expected or int(timing.split(b",")[-1]) != size:
            raise VideoInspectionError("packet SHA-256 differs")
        count += 1

    receive = lines(verify)
    os.lseek(fd, 0, os.SEEK_SET)
    output = ["-f", "framehash", "-hash", "sha256"] if hashing else ["-f", "rawvideo"]

    def discard(data: bytes) -> None:
        nonlocal count
        count += len(data)

    _stream_command(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-protocol_whitelist",
            "file,pipe",
            "-stream_loop",
            str(repeats - 1),
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgba",
            "-video_size",
            "1920x1080",
            "-framerate",
            "30",
            "-i",
            f"/dev/fd/{fd}",
            "-map",
            "0:v:0",
            "-c:v",
            "copy",
            *output,
            "pipe:1",
        ],
        receive if hashing else discard,
        120,
        pass_fds=(fd,),
    )
    receive(b"")
    if count != (repeats if hashing else repeats * size):
        raise VideoInspectionError("packet count differs")
