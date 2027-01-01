"""Exercise mixed synthetic inputs, real planning and normal cache use."""

from __future__ import annotations

import shutil
import subprocess
import sys
import time
from itertools import pairwise
from pathlib import Path

from pymo.duplicates import videos
from pymo.video_content import DerivedFingerprint, VideoInspectionError

from . import fixtures
from .measure import Case, batch, prepare


def cached_preview(root: Path, hits: int, misses: int) -> dict[str, object]:
    start = time.perf_counter()
    run = subprocess.run(
        [sys.executable, "-m", "pymo", "find-video-duplicates", str(root), "--summary"],
        capture_output=True,
        text=True,
        check=True,
        timeout=120,
    )
    elapsed = time.perf_counter() - start
    if (
        f"Fingerprint cache lookup: {hits} reusable record(s); {misses} fingerprint(s) required."
        not in run.stdout
        or f"Fingerprint cache update: {misses} new record(s) persisted;"
        not in run.stdout
    ):
        raise VideoInspectionError("unexpected cache accounting")
    return {"seconds": elapsed, "reused": hits, "persisted": misses}


def decisions(
    root: Path, cases: list[Case], results: list[DerivedFingerprint]
) -> tuple[list[list[videos.VideoRecord]], list[videos.VideoMove]]:
    records = videos.candidate_video_records([case.record for case in cases])
    by_hash = {
        case.record.byte_sha256: value
        for case, value in zip(cases, results, strict=True)
    }
    groups, skipped = videos.group_video_duplicates(records, by_hash)
    moves = videos.plan_video_moves(groups, root / "dups" / "vids", False, summary=True)
    if (
        skipped
        or len(by_hash) != 3
        or len(groups) != 1
        or len(moves) != 2
        or set(groups[0]) != {c.record for c in cases[:3]}
    ):
        raise VideoInspectionError("unexpected duplicate groups")
    return groups, moves


def smoke(root: Path) -> dict[str, object]:
    vids = root / "vids"
    vids.mkdir()
    first = fixtures.short(vids / "a.mkv", 440)
    copy = vids / "b.mkv"
    shutil.copyfile(first, copy)
    remux = fixtures.generate(
        vids / "c.mkv",
        [
            "-i",
            str(first),
            "-map",
            "0",
            "-metadata",
            "title=variant",
            "-c",
            "copy",
        ],
    )
    cache = [cached_preview(root, 0, 2), cached_preview(root, 2, 0)]
    changed = fixtures.short(vids / "d.mkv", 880)
    cache.append(cached_preview(root, 2, 1))
    cases = [prepare(root, path) for path in (first, copy, remux, changed)]
    reference = decisions(root, cases, [case.expected for case in cases])
    batches = []
    for method in (False, True):
        for workers in (1, 2):
            row, values = batch(root, cases, method, workers)
            if decisions(root, cases, values) != reference:
                raise VideoInspectionError("plan differs")
            batches.append(row)
    return {
        "cache": cache,
        "groups": len(reference[0]),
        "moves": len(reference[1]),
        "batches": batches,
    }


def check_suite(root: Path, suite: str) -> dict[str, object]:
    if suite == "smoke":
        return smoke(root)
    cases = [prepare(root, path) for path in fixtures.matrix(root)]
    p = cases[0].record.probe
    times = [int(row.split(b",")[0]) for row, _ in cases[0].rows]
    gaps = [b - a for a, b in pairwise(times)]
    if (
        (p.display_width, p.display_height) != (720, 1280)
        or p.audio_start_us is None
        or p.audio_start_us <= p.video_start_us
        or max(gaps, default=0) - min(gaps, default=0) < 10000
        or [len(case.rows) for case in cases] != [144, 48, 720, 125, 60, 2880, 14400]
    ):
        raise VideoInspectionError("matrix fixture properties differ")
    rows = []
    for method, count in ((False, 1), (True, 4), (True, 1), (False, 4)):
        row, _ = batch(root, cases, method, count)
        rows.append(row)
    return {"batches": rows, "frames": [len(c.rows) for c in cases]}
