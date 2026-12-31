"""Command line for an independent read-only collection analysis."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from pymo.analysis import analyze
from pymo.config import ConfigError, add_config_argument, load_config
from pymo.file_safety import FileChangedError
from pymo.logging_config import emit
from pymo.progress import format_bytes


def _summary(report: dict[str, Any]) -> None:
    inventory = report["inventory"]
    emit(
        f"Analysis {report['mode']} ({report['status']}): {inventory['files']} files, {inventory['directories']} subfolders, {format_bytes(inventory['bytes'])}"
    )
    for kind, counts in inventory["kinds"].items():
        parts = [f"{kind}: {counts['files']} files ({format_bytes(counts['bytes'])})"]
        for key in ("byte_identical", "content_only"):
            values = report["duplicates"][key]
            if values is not None and kind in values:
                amount = values[kind]
                parts.append(
                    f"{key.replace('_',' ')} extras: {amount['files']} ({format_bytes(amount['bytes'])})"
                )
        emit(" | ".join(parts))
    scope = report["scope"]
    emit(
        f"Ignored entry points: {scope['ignored_entry_points']}, tool state: {scope['tool_state_entries']}, review files excluded from comparison: {scope['review_excluded_from_duplicates']['files']}"
    )
    for reasons in (report["issues"], report["duplicates"]["unassessed_versions"]):
        for key, count in reasons.items():
            emit(f"Review {key}: {count}")
    emit("Estimates only. No files moved or storage reclaimed.")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pymo analyze",
        description="Analyze a collection in place without writing files.",
        allow_abbrev=False,
    )
    parser.add_argument("folder", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--inventory-only", action="store_true", help="skip hashing and decoding"
    )
    modes.add_argument(
        "--full",
        action="store_true",
        help="also compare distinct picture and video versions by exact content",
    )
    parser.add_argument(
        "--json", action="store_true", help="emit one path-private JSON report"
    )
    add_config_argument(parser)
    args = parser.parse_args(argv)
    mode = "inventory" if args.inventory_only else "full" if args.full else "bytes"
    try:
        folder = args.folder.expanduser()
        if folder.is_symlink() or not folder.is_dir():
            raise NotADirectoryError
        root = folder.resolve(strict=True)
        report = analyze(
            root, load_config(root, args.config), mode, show_progress=not args.json
        )
    except (ConfigError, FileChangedError, OSError, RuntimeError, ValueError):
        print(
            "Cannot analyze the collection safely. Check the root and configuration.",
            file=sys.stderr,
        )
        return 2
    if args.json:
        print(json.dumps(report, sort_keys=True, separators=(",", ":")))
    else:
        _summary(report)
    return 0 if report["status"] == "complete" else 1
