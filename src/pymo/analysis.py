"""Read-only analysis of one arbitrary-layout collection. No workspace or cache."""

from __future__ import annotations

import stat
import time
from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from PIL import Image

from pymo import __version__
from pymo.cache.hashes import sha256_descriptor
from pymo.classification import Classifier
from pymo.collection import CollectionLayout
from pymo.config import PymoConfig, load_config
from pymo.file_safety import FileChangedError, open_stable_file
from pymo.image_content import displayed_pixel_hash
from pymo.logging_config import emit
from pymo.migration.inventory import InventoryEntry, TreeDiscovery, discover_tree
from pymo.progress import ProgressMeter
from pymo.video_content import (
    VideoInspectionError,
    derive_fingerprint,
    probe_video,
    resolve_executable,
)

# Independent public contract. Never reinterpret the stable scan or migration schema.
ANALYSIS_SCHEMA_VERSION = 1


@dataclass(frozen=True)
class Observation:
    entry: InventoryEntry
    kind: str
    digest: str | None


def _read(
    tree: TreeDiscovery, config: PymoConfig, mode: str, issues: Counter[str], show: bool
) -> list[Observation]:
    classifier = Classifier(config.classification)
    if classifier.warning:
        issues["classification_fallback"] += 1
    observed = []
    meter = ProgressMeter(
        len(tree.entries),
        sum(e.size for e in tree.entries),
        config.performance.progress_interval_seconds,
    )
    for entry in tree.entries:
        try:
            with open_stable_file(tree.root, entry.path, entry.state, "analysis") as fd:
                kind, mime = classifier.classify(entry.path, fd)
                if mime.startswith("audio/"):
                    kind = "audio"
                elif kind == "other" and mime == "unknown":
                    kind = "unknown"
                digest = None if mode == "inventory" else sha256_descriptor(fd)
        except FileChangedError:
            issues["unstable_reads"] += 1
        except OSError:
            issues["read_errors"] += 1
        else:
            observed.append(Observation(entry, kind, digest))
        message = meter.advance("inspected", byte_count=entry.size)
        if show and message:
            emit(message)
    return observed


def _representatives(
    items: Sequence[Observation],
) -> tuple[list[Observation], list[Observation]]:
    # Same keeper order as the exact finders. Use the original path as final tie break.
    ordered = sorted(
        items,
        key=lambda v: (
            -v.entry.size,
            v.entry.state.modified_ns,
            str(v.entry.path).casefold(),
            str(v.entry.path),
        ),
    )
    seen = set()
    retained: list[Observation] = []
    extras: list[Observation] = []
    for item in ordered:
        assert item.digest is not None
        key = (item.kind, item.digest)
        (extras if key in seen else retained).append(item)
        seen.add(key)
    return retained, extras


def _content(
    root: Path, versions: list[Observation], config: PymoConfig, show: bool
) -> tuple[dict[Path, str], Counter[str]]:
    """Inspect one version at a time. A single distinct version has no peer."""
    by_kind: dict[str, list[InventoryEntry]] = defaultdict(list)
    for version in versions:
        by_kind[version.kind].append(version.entry)
    evidence: dict[Path, str] = {}
    problems: Counter[str] = Counter()
    for kind in ("picture", "video"):
        candidates = by_kind[kind]
        if len(candidates) < 2:
            continue
        ffprobe = ffmpeg = ""
        if kind == "video":
            try:
                ffprobe = resolve_executable(None, "ffprobe")
                ffmpeg = resolve_executable(None, "ffmpeg")
            except VideoInspectionError:
                problems["video_tools_unavailable"] += len(candidates)
                continue
        meter = ProgressMeter(
            len(candidates),
            sum(e.size for e in candidates),
            config.performance.progress_interval_seconds,
        )
        for number, entry in enumerate(candidates, 1):

            def heartbeat(active: int = number, tracker: ProgressMeter = meter) -> None:
                message = tracker.heartbeat("video analysis", active)
                if show and message:
                    emit(message)

            try:
                with open_stable_file(
                    root, entry.path, entry.state, "content analysis"
                ) as fd:
                    if kind == "picture":
                        fingerprint = displayed_pixel_hash(fd)
                    else:
                        probe = probe_video(fd, ffprobe)
                        fingerprint = derive_fingerprint(
                            fd,
                            probe,
                            ffmpeg,
                            config.video_duplicates.decode_timeout_seconds,
                            heartbeat,
                        ).digest
            except FileChangedError:
                problems["unstable_content"] += 1
            except (
                Image.DecompressionBombError,
                Image.DecompressionBombWarning,
                ValueError,
                OSError,
                SyntaxError,
                VideoInspectionError,
                OverflowError,
            ):
                problems[f"{kind}_uninspectable"] += 1
            else:
                evidence[entry.path] = fingerprint
            message = meter.advance(f"{kind} versions", byte_count=entry.size)
            if show and message:
                emit(message)
    return evidence, problems


def _amount(rows: Sequence[Observation]) -> dict[str, int]:
    return {"files": len(rows), "bytes": sum(row.entry.size for row in rows)}


def _totals(
    rows: Sequence[Observation], kinds: Sequence[str]
) -> dict[str, dict[str, int]]:
    return {kind: _amount([row for row in rows if row.kind == kind]) for kind in kinds}


def _stable_rows(
    tree: TreeDiscovery,
    current: TreeDiscovery,
    rows: list[Observation],
    issues: Counter[str],
) -> list[Observation]:
    if tree.root_identity != current.root_identity:
        raise FileChangedError("Collection root changed")
    before = set(tree.entries)
    after = set(current.entries)
    issues["changed_entries"] += len(
        {r.path for r in before.symmetric_difference(after)}
    )
    issues["changed_directories"] += len(
        set(tree.directories) ^ set(current.directories)
    )
    for name in ("symbolic_links", "non_regular", "unreadable", "changed"):
        issues[name] += len(set(getattr(tree, name)) | set(getattr(current, name)))
    issues["traversal_errors"] += max(tree.traversal_errors, current.traversal_errors)
    return [row for row in rows if row.entry in after]


def _review_identity(tree: TreeDiscovery) -> tuple[Path, int, int] | None:
    """Match the volume's spelling, including case-insensitive aliases."""
    canonical = CollectionLayout(tree.root).dups
    try:
        expected = canonical.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISDIR(expected.st_mode):
        return None
    for path in tree.directories + tree.ignored:
        if path.parent == tree.root:
            value = path.lstat()
            if (value.st_dev, value.st_ino) == (expected.st_dev, expected.st_ino):
                return path, value.st_dev, value.st_ino
    raise FileChangedError("Cannot establish review directory identity")


def analyze(
    root: Path, config: PymoConfig, mode: str, *, show_progress: bool = False
) -> dict[str, Any]:
    """Report disjoint extras and scope limitations without exposing file identities."""
    if mode not in {"inventory", "bytes", "full"}:
        raise ValueError("Unknown analysis mode")
    started = datetime.now(UTC)
    clock = time.monotonic()
    tree = discover_tree(root, config)
    issues: Counter[str] = Counter()
    identity = _review_identity(tree)
    rows = _read(tree, config, mode, issues, show_progress)

    def in_review(row: Observation) -> bool:
        return identity is not None and identity[0] in row.entry.path.parents

    eligible = [row for row in rows if not in_review(row)]
    content: dict[Path, str] = {}
    skipped: Counter[str] = Counter()
    if mode == "full":
        versions, _ = _representatives(eligible)
        content, skipped = _content(root, versions, config, show_progress)
    current = discover_tree(root, config)
    if _review_identity(current) != identity:
        raise FileChangedError("Review directory changed")
    if load_config(root, config.custom_path) != config:
        raise FileChangedError("Configuration changed")
    rows = _stable_rows(tree, current, rows, issues)
    if skipped["unstable_content"]:
        issues["unstable_content"] += skipped.pop("unstable_content")
    review = [row for row in rows if in_review(row)]
    eligible = [row for row in rows if not in_review(row)]
    kinds = ("picture", "video", "audio", "other", "unknown")
    byte_counts = content_counts = None
    if mode != "inventory":
        unique, repeats = _representatives(eligible)
        byte_counts = _totals(repeats, kinds)
        if mode == "full":
            matched = [
                Observation(v.entry, v.kind, content[v.entry.path])
                for v in unique
                if v.entry.path in content
            ]
            _, variants = _representatives(matched)
            content_counts = _totals(variants, ("picture", "video"))
    complete = not any(issues.values())
    status = "complete" if complete and not skipped else "partial"
    return {
        "schema_version": ANALYSIS_SCHEMA_VERSION,
        "report_type": "collection-analysis",
        "tool_version": __version__,
        "analysis_id": str(uuid4()),
        "started_at": started.isoformat(),
        "completed_at": datetime.now(UTC).isoformat(),
        "elapsed_seconds": time.monotonic() - clock,
        "mode": mode,
        "status": status,
        "scope": {
            "custom_config": config.custom_path is not None,
            "ignored_entry_points": len(tree.ignored),
            "tool_state_entries": len(tree.tool_state),
            "review_excluded_from_duplicates": _amount(review),
        },
        "inventory": {
            **_amount(rows),
            "directories": len(tree.directories),
            "kinds": _totals(rows, kinds),
            "complete": complete,
        },
        "issues": {k: v for k, v in issues.items() if v},
        "duplicates": {
            "byte_identical": byte_counts,
            "content_only": content_counts,
            "unassessed_versions": dict(skipped),
        },
    }
