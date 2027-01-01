"""Shared exact displayed-image normalization.

This module owns the content definition used by both duplicate analysis and
migration evidence.  It deliberately does not own discovery, cache policy, or
mutation planning.
"""

from __future__ import annotations

import hashlib
import os
import warnings

from PIL import Image, ImageOps

from pymo.gif_content import inspect_gif

# Persisted v2 adds all-frame GIF playback and stricter framing checks.
DISPLAYED_PIXEL_ALGORITHM = "displayed-pixels-rgba-v2"


def displayed_pixel_hash(descriptor: int) -> str:
    """Hash a supported GIF sequence or one EXIF-oriented still image.

    RGBA conversion makes equivalent RGB, palette, and grayscale images
    comparable. Other multi-frame formats require separate playback rules.
    """

    gif = inspect_gif(descriptor, fingerprint=True)
    if gif is not None:
        if gif.fingerprint is None:
            raise ValueError("unsupported GIF playback")
        return gif.fingerprint
    os.lseek(descriptor, 0, os.SEEK_SET)
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            with Image.open(stream) as opened:
                if getattr(opened, "n_frames", 1) != 1:
                    raise ValueError("animated or multi-page image")

                image = ImageOps.exif_transpose(opened)
                rgba = image.convert("RGBA")

                digest = hashlib.sha256()
                digest.update(rgba.width.to_bytes(8, "big"))
                digest.update(rgba.height.to_bytes(8, "big"))
                digest.update(rgba.tobytes())
                return digest.hexdigest()
