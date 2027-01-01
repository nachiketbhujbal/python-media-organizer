"""Generate only synthetic inputs under a private temporary directory."""

import subprocess
from pathlib import Path


def generate(path: Path, args: list[str]) -> Path:
    subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-n", *args, str(path)],
        capture_output=True,
        check=True,
        timeout=300,
    )
    return path


def source(spec: str) -> list[str]:
    return ["-f", "lavfi", "-i", "testsrc2=" + spec]


def scaling(root: Path) -> Path:
    return generate(
        root / "scaling.mp4",
        [
            *source("s=1920x1080:r=30:d=4"),
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=48000:cl=stereo:d=4",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-c:a",
            "aac",
        ],
    )


def short(path: Path, frequency: int) -> Path:
    return generate(
        path,
        [
            *source("s=96x64:r=8:d=1"),
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency={frequency}:sample_rate=8000:d=1",
            "-c:v",
            "ffv1",
            "-c:a",
            "pcm_s16le",
        ],
    )


def matrix(root: Path) -> list[Path]:
    """Cover multiple codecs, frame sizes and durations without a full cross product."""
    x264 = ["-c:v", "libx264", "-preset", "veryfast"]
    rotated = generate(
        root / "base.mp4",
        [
            *source("s=1280x720:r=60:d=3"),
            "-itsoffset",
            "0.25",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=440:sample_rate=44100:d=2",
            "-vf",
            r"select=not(eq(mod(n\,5)\,2))",
            "-fps_mode",
            "vfr",
            *x264,
            "-c:a",
            "aac",
        ],
    )
    return [
        generate(
            root / "rotation.mp4",
            ["-display_rotation:v:0", "90", "-i", str(rotated), "-c", "copy"],
        ),
        generate(
            root / "high.mp4",
            [
                *source("s=3840x2160:r=24:d=2"),
                "-c:v",
                "libx265",
                "-preset",
                "ultrafast",
                "-x265-params",
                "log-level=error",
            ],
        ),
        generate(
            root / "web.webm",
            [
                *source("s=854x480:r=24:d=30"),
                "-c:v",
                "libvpx-vp9",
                "-speed",
                "8",
                "-deadline",
                "realtime",
            ],
        ),
        generate(
            root / "rgb.mkv",
            [*source("s=320x180:r=25:d=5"), "-pix_fmt", "bgr0", "-c:v", "ffv1"],
        ),
        generate(
            root / "modern.mp4",
            [*source("s=1920x1080:r=60:d=1"), "-c:v", "libsvtav1", "-preset", "12"],
        ),
        generate(root / "medium.mp4", source("s=640x360:r=24:d=120") + x264),
        generate(root / "long.mp4", source("s=160x90:r=24:d=600") + x264),
    ]
