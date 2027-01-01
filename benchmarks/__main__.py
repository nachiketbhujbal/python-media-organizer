"""Synthetic experiments only. No user collection input or runtime switches."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import ssl
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pymo
from pymo.progress import ProgressMeter
from pymo.video_content import VideoInspectionError, ffmpeg_version, ffprobe_version

from . import fixtures, packets
from .measure import Case, batch, controls, prepare


def sweep(
    root: Path, cases: list[Case], rounds: int, workers: tuple[int, ...]
) -> list[dict[str, object]]:
    schedule = [(method, count) for count in workers for method in (False, True)]
    progress = ProgressMeter(rounds * len(schedule), None, 60)
    trials = []
    for index in range(rounds):
        offset = index * 5 % len(schedule)
        order = schedule[offset:] + schedule[:offset]
        for prototype, count in (reversed(order) if index % 2 else order):
            row, _ = batch(root, cases, prototype, count)
            row["round"] = index + 1
            if progress.advance("batches"):
                print(
                    json.dumps(
                        {
                            "completed_batches": progress.completed_items,
                            "seconds": progress.elapsed,
                        }
                    ),
                    file=sys.stderr,
                    flush=True,
                )
            trials.append(row)
    return trials


def experiment(root: Path, suite: str) -> dict[str, object]:
    result: dict[str, object] = {
        "suite": suite,
        "pymo": pymo.__version__,
        "python": platform.python_version(),
        "platform": platform.system(),
        "machine": platform.machine(),
        "cpus": os.cpu_count(),
        "ssl": ssl.OPENSSL_VERSION,
        "hash_backend": type(hashlib.sha256()).__module__,
        "ffmpeg": ffmpeg_version("ffmpeg").split()[2],
        "ffprobe": ffprobe_version("ffprobe").split()[2],
    }
    if suite == "packets":
        result["packets"] = packets.control(root)
    elif suite == "scaling":
        clip = prepare(root, fixtures.scaling(root))
        if clip.expected.video_frames != 120 or not clip.expected.audio_bytes:
            raise VideoInspectionError("incorrect scaling fixture")
        result["controls"] = [controls(root, clip) for _ in range(3)]
        result["batches"] = sweep(root, [clip] * 12, 3, (1, 2, 3, 4, 6, 8))
    else:
        from .checks import check_suite

        result.update(check_suite(root, suite))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "--suite", choices=("smoke", "packets", "scaling", "matrix"), default="smoke"
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="generate and test temporary synthetic clips",
    )
    args = parser.parse_args()
    if not args.apply:
        print(f"Preview only. Use --apply to run the synthetic {args.suite} suite.")
        return 0
    start = time.perf_counter()
    try:
        with tempfile.TemporaryDirectory(prefix="pymo-bench-") as folder:
            result = experiment(Path(folder).resolve(), args.suite)
    except KeyboardInterrupt:
        print(
            f"Benchmark interrupted after {time.perf_counter()-start:.2f}s.",
            file=sys.stderr,
        )
        return 130
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        print(
            f"Benchmark failed after {time.perf_counter()-start:.2f}s ({type(error).__name__}). No result.",
            file=sys.stderr,
        )
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
