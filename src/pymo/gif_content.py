"""Descriptor-pinned GIF framing, playback controls and sequential decoding."""

from __future__ import annotations

import hashlib
import os
import struct
import warnings
from collections.abc import Iterator
from dataclasses import dataclass
from typing import BinaryIO

from PIL import Image


@dataclass(frozen=True)
class GifInspection:
    frames: int
    supported: bool
    fingerprint: str | None


@dataclass(frozen=True)
class _Layout:
    size: tuple[int, int]
    count: int
    controls: bytes
    supported: bool
    timed: bool


def _read(stream: BinaryIO, length: int) -> bytes:
    value = stream.read(length)
    if len(value) != length:
        raise ValueError("truncated GIF block")
    return value


def _byte(stream: BinaryIO) -> int:
    return _read(stream, 1)[0]


def _palette(stream: BinaryIO, flags: int) -> bytes:
    return _read(stream, 3 << ((flags & 7) + 1)) if flags & 128 else b""


def _skip_blocks(stream: BinaryIO) -> None:
    while length := _byte(stream):
        _read(stream, length)


def _codes(stream: BinaryIO, minimum: int) -> Iterator[int]:
    """Read GIF's little-endian variable-width codes across block boundaries."""
    clear = 1 << minimum
    width = minimum + 1
    next_code = clear + 2
    bits = packed = 0
    first = True
    while length := _byte(stream):
        block = _read(stream, length)
        for offset, byte in enumerate(block):
            packed |= byte << bits
            bits += 8
            while bits >= width:
                code = packed & ((1 << width) - 1)
                packed >>= width
                bits -= width
                if code == clear + 1:
                    # FFmpeg can zero-pad an exactly byte-aligned ending by
                    # one byte, including across a sub-block boundary.
                    tail = block[offset + 1 :]
                    following = _byte(stream)
                    if not bits and not tail and following == 1:
                        tail = _read(stream, 1)
                        following = _byte(stream)
                    if following or (tail and (bits or tail != b"\0")):
                        raise ValueError("extra GIF image data")
                    return
                yield code
                if code == clear:
                    width = minimum + 1
                    next_code = clear + 2
                    first = True
                elif first:
                    first = False
                elif next_code < 4096:
                    next_code += 1
                    if next_code == 1 << width and width < 12:
                        width += 1
    raise ValueError("missing GIF end-of-information code")


def _image_data(stream: BinaryIO, colors: int, pixels: int) -> None:
    """Verify expansion lengths without storing or rendering the raster.

    Pillow can stop once the canvas fills, before the end of the code stream.
    Each dictionary entry expands to the previous phrase plus one symbol.
    """
    minimum = _byte(stream)
    if not 2 <= minimum <= 8:
        raise ValueError("invalid GIF code size")
    clear = 1 << minimum
    lengths = [1] * 4096
    next_code = clear + 2
    previous = 0
    for code in _codes(stream, minimum):
        if code == clear:
            next_code = clear + 2
            previous = 0
            continue
        if code < clear and code >= colors:
            raise ValueError("invalid GIF palette index")
        if code > next_code or (code == next_code and not previous):
            raise ValueError("invalid GIF dictionary reference")
        length = previous + 1 if code == next_code else lengths[code]
        pixels -= length
        if pixels < 0:
            raise ValueError("excess GIF pixels")
        if previous and next_code < 4096:
            lengths[next_code] = previous + 1
            next_code += 1
        previous = length
    if pixels:
        raise ValueError("incomplete GIF pixel stream")


def _frame(
    stream: BinaryIO, size: tuple[int, int], palette: bytes, control: bytes
) -> bytes:
    rect = _read(stream, 8)
    x, y, width, height = struct.unpack("<4H", rect)
    flags = _byte(stream)
    if (
        flags & 0x18
        or not width
        or not height
        or x + width > size[0]
        or y + height > size[1]
    ):
        raise ValueError("invalid GIF frame bounds or flags")
    colors = _palette(stream, flags) or palette
    if not colors or (control and control[0] & 1 and control[3] * 3 >= len(colors)):
        raise ValueError("invalid GIF color table")
    _image_data(stream, len(colors) // 3, width * height)
    return rect


def _layout(stream: BinaryIO) -> _Layout:
    """Check framing independently of Pillow's tolerant end-of-sequence logic."""
    _read(stream, 6)
    width, height, flags, background, aspect = struct.unpack("<HHBBB", _read(stream, 7))
    size = (width, height)
    palette = _palette(stream, flags)
    if not width or not height or (palette and background * 3 >= len(palette)):
        raise ValueError("invalid GIF logical screen")
    controls = hashlib.sha256()
    controls.update(bytes([aspect, background, bool(palette)]))
    controls.update(palette[background * 3 : background * 3 + 3])
    count = 0
    pending = b""
    loop = b""
    supported = True
    timed = False
    while True:
        marker = _byte(stream)
        if marker == 0x3B:
            if not count or pending or stream.read(1):
                raise ValueError("invalid GIF trailer")
            controls.update(loop)
            return _Layout(
                size, count, controls.digest(), supported, timed or bool(loop)
            )
        if marker == 0x2C:
            rect = _frame(stream, size, palette, pending)
            # Preserve explicit zero delays and disposal 0, which some readers
            # replace with values inherited from an earlier frame.
            controls.update(rect + bytes([len(pending)]) + pending)
            count += 1
            pending = b""
            continue
        if marker != 0x21:
            raise ValueError("invalid GIF block")
        label = _byte(stream)
        if label == 0xF9:
            if pending or _byte(stream) != 4:
                raise ValueError("ambiguous GIF frame control")
            pending = _read(stream, 4)
            if _byte(stream) or pending[0] & 0xF0:
                raise ValueError("invalid GIF frame control")
            if pending[0] & 2:
                supported = False  # Playback depends on user input.
            timed |= pending[1:3] != b"\0\0"
        elif label == 0xFF:
            if _byte(stream) != 11:
                raise ValueError("invalid GIF application block")
            if _read(stream, 11) == b"NETSCAPE2.0":
                if loop or count or _read(stream, 2) != b"\x03\x01":
                    raise ValueError("ambiguous GIF loop")
                loop = _read(stream, 2)
                if _byte(stream):
                    raise ValueError("invalid GIF loop terminator")
            else:
                supported = False
                _skip_blocks(stream)
        else:
            if label != 0xFE:  # Comments have no rendering semantics.
                supported = False
                if label == 0x01:  # A plain text block consumes its control.
                    pending = b""
            _skip_blocks(stream)


def inspect_gif(descriptor: int, *, fingerprint: bool = False) -> GifInspection | None:
    """Recognize by content and require a successful load of every declared frame."""
    if os.pread(descriptor, 6, 0) not in (b"GIF87a", b"GIF89a"):
        return None
    with os.fdopen(os.dup(descriptor), "rb") as stream, warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        stream.seek(0)
        layout = _layout(stream)
        stream.seek(0)
        digest = hashlib.sha256() if fingerprint and layout.supported else None
        if digest is not None:
            if layout.count > 1 or layout.timed:
                digest.update(b"pymo-gif-playback\0")
                digest.update(layout.count.to_bytes(8, "big"))
                digest.update(layout.controls)
            for dimension in layout.size:
                digest.update(dimension.to_bytes(8, "big"))
        try:
            with Image.open(stream, formats=["GIF"]) as image:
                for index in range(layout.count):
                    image.seek(index)
                    image.load()
                    if image.size != layout.size:
                        raise ValueError("inconsistent GIF canvas")
                    if digest is not None:
                        digest.update(image.convert("RGBA").tobytes())
        except (
            EOFError,
            IndexError,
            SyntaxError,
            struct.error,
            OverflowError,
        ) as error:
            raise ValueError("GIF frame decode failed") from error
    return GifInspection(
        layout.count, layout.supported, digest.hexdigest() if digest else None
    )
