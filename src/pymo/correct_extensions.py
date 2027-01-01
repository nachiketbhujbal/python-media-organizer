#!/usr/bin/env python3
"""Correct and normalize verified media extensions without changing file bytes."""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from pymo.action_log import (
    Action,
    ActionConflict,
    ActionLog,
    ActionLogError,
    NoUndoableRun,
    ToolId,
)
from pymo.cache.hashes import sha256_descriptor
from pymo.classification import Classifier
from pymo.config import (
    ConfigError,
    PymoConfig,
    add_config_argument,
    add_show_ignored_argument,
    ignored_messages,
    load_config,
)
from pymo.discovery import DiscoveryError
from pymo.duplicates.videos import VideoInspectionError, resolve_executable
from pymo.extension_truth import (
    ExtensionEvidenceError,
    inspect_image_format,
    inspect_video_container,
    protected_image_signature,
)
from pymo.file_safety import (
    FileChangedError,
    FileState,
    open_stable_file,
    sole_suffix_spelling,
    suffix_case_change,
)
from pymo.logging_config import emit as print
from pymo.migration.outcome import (
    MigrationOutcomeError,
    add_outcome_argument,
    decision_digest,
    decision_digest_matches,
    outcome_record,
    write_outcome,
)
from pymo.migration.private_io import PrivateIO
from pymo.organize import available_target, discover_files, path_key
from pymo.progress import ProgressMeter


class CorrectionAnalysisError(RuntimeError):
    """A complete correction plan cannot be established safely."""


@dataclass(frozen=True)
class CorrectionRecord:
    source: Path
    target: Path
    kind: str
    state: FileState
    byte_sha256: str
    normalization: bool


@dataclass(frozen=True)
class CorrectionAnalysis:
    plan: tuple[CorrectionRecord, ...]
    already_truthful: int
    unsupported_or_ambiguous: int
    uninspectable: int
    skipped_links: tuple[Path, ...]
    ignored: tuple[Path, ...]
    classifier_warning: str | None

    @property
    def normalizations(self) -> int:
        return sum(record.normalization for record in self.plan)


def _policy_for_image(
    descriptor: int, config: PymoConfig, suffix: str, mime_type: str
) -> tuple[str, ...] | None:
    policy = config.extension_correction
    if suffix in policy.protected_source_extensions:
        if suffix not in {".heic", ".heif"}:
            return None
        signature = protected_image_signature(descriptor)
        if signature is None:
            return None
        if mime_type not in {
            "unknown",
            "application/octet-stream",
            f"image/{signature.lower()}",
        }:
            raise ExtensionEvidenceError("conflicting protected image type")
        if inspect_image_format(descriptor) != signature:
            raise ExtensionEvidenceError("conflicting protected image decode")
        return policy.image_formats.get(signature)
    return policy.image_formats.get(inspect_image_format(descriptor))


def _correction_target(
    path: Path, canonical: str, occupied: set[str], claimed_case_slots: set[str]
) -> Path:
    desired = path.with_suffix(canonical)
    # The original already reserves this folded slot. An independent target,
    # even a hard link to the same bytes, must still use collision numbering.
    if (
        suffix_case_change(path, desired)
        and path_key(desired) not in claimed_case_slots
        and (not os.path.lexists(desired) or sole_suffix_spelling(path, desired))
    ):
        claimed_case_slots.add(path_key(desired))
        return desired
    return available_target(desired, occupied)


def _policy_for_video(
    descriptor: int,
    ffprobe: str,
    families: Mapping[str, tuple[str, ...]],
) -> tuple[str, ...] | None:
    evidence = inspect_video_container(descriptor, ffprobe)
    return families.get(evidence.family)


def analyze_corrections(
    root: Path,
    config: PymoConfig,
    ffprobe_path: Path | None = None,
    *,
    show_progress: bool = True,
    preserve_valid_extensions: bool = False,
) -> CorrectionAnalysis:
    """Discover and inspect a complete collection without mutating it."""

    paths, skipped_links, ignored = discover_files(root, config)
    preserve = (
        preserve_valid_extensions
        or config.extension_correction.preserve_valid_extensions
    )
    classifier = Classifier(config.classification)
    occupied = {path_key(path) for path in paths}
    claimed_case_slots: set[str] = set()
    plan: list[CorrectionRecord] = []
    already_truthful = 0
    unsupported_or_ambiguous = 0
    uninspectable = 0
    ffprobe: str | None = None
    progress = ProgressMeter(
        len(paths), None, config.performance.progress_interval_seconds
    )

    if show_progress:
        print(f"Inspecting extension truth for {len(paths)} file(s) in {root}")
    for path in sorted(paths, key=lambda p: (path_key(p), str(p))):
        try:
            state = FileState.capture(path)
            with open_stable_file(
                root, path, state, "extension correction"
            ) as descriptor:
                kind, mime_type = classifier.classify(path, descriptor)
                suffix = path.suffix.casefold()
                accepted: tuple[str, ...] | None = None
                inspection_failed = False
                try:
                    if kind == "picture":
                        accepted = _policy_for_image(
                            descriptor, config, suffix, mime_type
                        )
                    elif (
                        kind == "video"
                        and suffix
                        not in config.extension_correction.protected_source_extensions
                    ):
                        if ffprobe is None:
                            ffprobe = resolve_executable(ffprobe_path, "ffprobe")
                        accepted = _policy_for_video(
                            descriptor,
                            ffprobe,
                            config.extension_correction.video_families,
                        )
                except ExtensionEvidenceError:
                    uninspectable += 1
                    inspection_failed = True
                if kind in {"picture", "video"}:
                    if inspection_failed:
                        pass
                    elif accepted is None:
                        unsupported_or_ambiguous += 1
                    elif path.suffix == accepted[0] or (
                        preserve and suffix in accepted
                    ):
                        already_truthful += 1
                    else:
                        target = _correction_target(
                            path, accepted[0], occupied, claimed_case_slots
                        )
                        if config.ignores_file(target, root):
                            raise CorrectionAnalysisError(
                                "correction would enter ignored scope"
                            )
                        digest = sha256_descriptor(descriptor)
                        plan.append(
                            CorrectionRecord(
                                source=path,
                                target=target,
                                kind=kind,
                                state=state,
                                byte_sha256=digest,
                                normalization=suffix in accepted,
                            )
                        )
        except FileChangedError as error:
            raise CorrectionAnalysisError(
                "a file changed while extension truth was inspected"
            ) from error
        progress_message = progress.advance("inspected")
        if progress_message and show_progress:
            print(f"  {progress_message}")

    return CorrectionAnalysis(
        plan=tuple(plan),
        already_truthful=already_truthful,
        unsupported_or_ambiguous=unsupported_or_ambiguous,
        uninspectable=uninspectable,
        skipped_links=tuple(skipped_links),
        ignored=tuple(ignored),
        classifier_warning=classifier.warning,
    )


def describe_action(root: Path, action: Action, apply: bool) -> None:
    assert action.before and action.after
    verb = "correct extension" if apply else "would correct extension"
    print(f"\n{verb}: {root / action.before}\n  to: {root / action.after}")


def undo_corrections(root: Path, apply: bool) -> int:
    log = ActionLog(root)
    try:
        plan = log.plan_undo(ToolId.CORRECT_EXTENSIONS)
    except NoUndoableRun as error:
        print(str(error), file=sys.stderr)
        return 2
    except (ActionConflict, ActionLogError, OSError) as error:
        print(f"Cannot safely undo extension correction: {error}", file=sys.stderr)
        return 1

    print(f"Using action log: {log.path}")
    print(f"Extension-correction run: {plan.target.run_id}")
    for action in plan.actions:
        describe_action(root, action, apply)
    if not apply:
        print(f"\nWould reverse {len(plan.actions)} extension correction(s).")
        if plan.actions:
            print("Dry run only. Add --apply after reviewing this list.")
        return 0

    try:
        result = log.apply_undo(ToolId.CORRECT_EXTENSIONS)
    except (ActionConflict, ActionLogError, OSError) as error:
        print(f"Extension-correction undo failed safely: {error}", file=sys.stderr)
        return 1
    print(f"\nReversed {result.action_count} extension correction(s).")
    print("Verification passed: every recorded extension correction was reversed.")
    return 0


def _actions(root: Path, plan: tuple[CorrectionRecord, ...]) -> list[Action]:
    return [
        Action.for_evidenced_file(
            root,
            record.source,
            record.target,
            "RENAME",
            record.state,
            record.byte_sha256,
        )
        for record in plan
    ]


def apply_correction_plan(root: Path, plan: tuple[CorrectionRecord, ...]) -> Path:
    actions = _actions(root, plan)
    log = ActionLog(root)
    with log.transaction(ToolId.CORRECT_EXTENSIONS) as transaction:
        for action in actions:
            transaction.perform(action)
        transaction.commit()
    return log.path


def verify_correction_plan(
    root: Path,
    plan: tuple[CorrectionRecord, ...],
) -> tuple[CorrectionRecord, ...]:
    failures: list[CorrectionRecord] = []
    for record in plan:
        try:
            current = FileState.capture(record.target)
            if os.path.lexists(record.source) and not sole_suffix_spelling(
                record.target, record.source
            ):
                failures.append(record)
                continue
            if (
                current.device != record.state.device
                or current.inode != record.state.inode
                or current.size != record.state.size
            ):
                failures.append(record)
                continue
            with open_stable_file(
                root, record.target, current, "extension-correction verification"
            ) as descriptor:
                if sha256_descriptor(descriptor) != record.byte_sha256:
                    failures.append(record)
        except (FileChangedError, OSError):
            failures.append(record)
    return tuple(failures)


def report_evidence_counts(analysis: CorrectionAnalysis, *, apply: bool) -> None:
    normalized = analysis.normalizations
    corrected = len(analysis.plan) - normalized
    verb = "Corrected" if apply else "Would correct"
    operation = "normalized" if apply else "normalize"
    print(
        f"\n{verb} {corrected} media extension(s) and {operation} {normalized} valid extension(s)."
    )
    print(f"Already truthful: {analysis.already_truthful} media file(s).")
    print(
        "Unsupported or ambiguous extension evidence: "
        f"{analysis.unsupported_or_ambiguous} media file(s)."
    )
    if analysis.uninspectable:
        print(
            "Media that could not be inspected conclusively: "
            f"{analysis.uninspectable} file(s)."
        )


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Correct false extensions and normalize verified media to canonical lowercase extensions."
    )
    parser.add_argument(
        "folder", type=Path, help="collection directory whose extensions to check"
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="perform corrections (without this option, the command is a dry run)",
    )
    parser.add_argument(
        "--undo",
        action="store_true",
        help=(
            "reverse the newest active extension-correction run; this is also "
            "a dry run unless --apply is supplied"
        ),
    )
    parser.add_argument("--ffprobe", type=Path, help="explicit ffprobe executable path")
    parser.add_argument(
        "--preserve-valid-extensions",
        action="store_true",
        help="keep valid aliases and capitalization while correcting false extensions",
    )
    add_config_argument(parser)
    add_show_ignored_argument(parser)
    add_outcome_argument(parser)
    args = parser.parse_args(argv)
    if args.undo and args.preserve_valid_extensions:
        parser.error("--preserve-valid-extensions cannot be combined with --undo")
    return args


def _write_migration_outcome(
    path: Path | None,
    root: Path,
    *,
    apply: bool,
    plan: Sequence[CorrectionRecord],
    files: int,
    status: int,
    private_io: PrivateIO | None = None,
) -> int:
    if path is None:
        return status
    try:
        write_outcome(
            path,
            outcome_record(
                "correct-extensions",
                "transformation",
                "observed" if apply else "preview",
                status,
                {
                    "operation": "extension-correction",
                    "files": files,
                    "directories_created": 0,
                    "directories_removed": 0,
                    "decision_digest": _decision_digest(root, plan),
                },
            ),
            root,
            private_io=private_io,
        )
    except MigrationOutcomeError:
        print("Migration outcome could not be recorded safely.", file=sys.stderr)
        return 1
    return status


def _decision_digest(root: Path, plan: Sequence[CorrectionRecord]) -> str:
    return decision_digest(
        "extension-correction",
        [
            {
                "source": record.source.relative_to(root).as_posix(),
                "target": record.target.relative_to(root).as_posix(),
                "kind": record.kind,
                "byte_sha256": record.byte_sha256,
            }
            for record in plan
        ],
    )


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    root = args.folder.expanduser().resolve()
    if not root.is_dir():
        print(f"Not a directory: {root}", file=sys.stderr)
        return 2
    if args.undo:
        return undo_corrections(root, args.apply)

    try:
        config = load_config(root, args.config)
    except ConfigError as error:
        print(f"Cannot use configuration: {error}", file=sys.stderr)
        return 2
    try:
        analysis = analyze_corrections(
            root,
            config,
            args.ffprobe,
            preserve_valid_extensions=args.preserve_valid_extensions,
        )
    except VideoInspectionError as error:
        print(str(error), file=sys.stderr)
        return 2
    except (CorrectionAnalysisError, DiscoveryError, OSError) as error:
        print(f"Extension correction cannot safely continue: {error}", file=sys.stderr)
        return 1

    if analysis.classifier_warning:
        print(f"Warning: {analysis.classifier_warning}")
    for record in analysis.plan:
        verb = "normalize" if record.normalization else "correct"
        print(
            f"\n{record.kind.upper()}\n"
            f"  {'' if args.apply else 'would '}{verb} extension: "
            f"{record.source}\n"
            f"  to: {record.target}"
        )
    if analysis.skipped_links:
        print(f"\nSkipped {len(analysis.skipped_links)} symbolic link(s):")
        for path in analysis.skipped_links:
            print(f"  {path}")
    for number, message in enumerate(
        ignored_messages(list(analysis.ignored), root, args.show_ignored)
    ):
        print(f"\n{message}" if number == 0 else message)

    if not args.apply:
        report_evidence_counts(analysis, apply=False)
        if analysis.plan:
            print("Dry run only. Add --apply after reviewing this list.")
        return _write_migration_outcome(
            args.migration_outcome,
            root,
            apply=False,
            plan=analysis.plan,
            files=len(analysis.plan),
            status=0,
            private_io=args.migration_private_binding,
        )

    if not decision_digest_matches(
        args.migration_decision_digest, _decision_digest(root, analysis.plan)
    ):
        print(
            "Extension correction stopped safely: the current plan differs from the reviewed preview.",
            file=sys.stderr,
        )
        return 1

    if not analysis.plan:
        report_evidence_counts(analysis, apply=True)
        return _write_migration_outcome(
            args.migration_outcome,
            root,
            apply=True,
            plan=analysis.plan,
            files=0,
            status=0,
            private_io=args.migration_private_binding,
        )

    try:
        log_path = apply_correction_plan(root, analysis.plan)
    except (ActionConflict, ActionLogError, OSError) as error:
        print(f"\nExtension correction stopped safely: {error}", file=sys.stderr)
        print(
            "Any completed corrections remain recorded and can be inspected "
            "with --undo.",
            file=sys.stderr,
        )
        return 1

    failures = verify_correction_plan(root, analysis.plan)
    report_evidence_counts(analysis, apply=True)
    print(f"Action log: {log_path}")
    if failures:
        print("\nExtension-correction verification needs attention:")
        for record in failures:
            print(f"  {record.source} -> {record.target}")
        return _write_migration_outcome(
            args.migration_outcome,
            root,
            apply=True,
            plan=analysis.plan,
            files=len(analysis.plan),
            status=1,
            private_io=args.migration_private_binding,
        )
    print("Verification passed: every planned extension correction was completed.")
    return _write_migration_outcome(
        args.migration_outcome,
        root,
        apply=True,
        plan=analysis.plan,
        files=len(analysis.plan),
        status=0,
        private_io=args.migration_private_binding,
    )


if __name__ == "__main__":
    raise SystemExit(main())
