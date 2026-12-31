"""Private, fail-closed restart state for guided migration."""

from __future__ import annotations

import fcntl
import json
import os
import stat
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

from pymo.migration.private_io import PrivateIO, unique_record
from pymo.migration.workflow import CoordinatorOptions, _stages

# This identifies the private restart-state compatibility contract. Version 6
# binds an explicit quarantine method, reserve and destination, and records its
# preview/apply attempts without treating restart bookkeeping as move evidence.
MIGRATION_STATE_SCHEMA_VERSION = 6


class MigrationCoordinatorError(RuntimeError):
    """The guided workflow cannot safely continue."""


@dataclass(frozen=True)
class Attempt:
    stage: str
    action: Literal[
        "run",
        "acknowledge-status",
        "acknowledge-review",
        "confirm-quarantine",
        "retain-dups",
        "quarantine-preview",
        "quarantine-apply",
        "signoff",
    ]
    exit_status: int
    completed_at: str
    log_file: str | None
    apply: bool
    duration_milliseconds: int = 0
    outcome_file: str | None = None

    def as_json(self) -> dict[str, bool | int | str | None]:
        return {
            "stage": self.stage,
            "action": self.action,
            "exit_status": self.exit_status,
            "completed_at": self.completed_at,
            "log_file": self.log_file,
            "apply": self.apply,
            "duration_milliseconds": self.duration_milliseconds,
            "outcome_file": self.outcome_file,
        }


@dataclass(frozen=True)
class MigrationState:
    tool_version: str
    baseline: Path
    working: Path
    options: CoordinatorOptions
    next_stage: int
    attempts: tuple[Attempt, ...]
    created_at: str
    updated_at: str
    unattended_policy_sha256: str | None = None
    private_io: PrivateIO | None = None

    def as_json(self) -> dict[str, Any]:
        return {
            "schema_version": MIGRATION_STATE_SCHEMA_VERSION,
            "tool_version": self.tool_version,
            "baseline": str(self.baseline),
            "working": str(self.working),
            "options": self.options.as_json(),
            "next_stage": self.next_stage,
            "attempts": [attempt.as_json() for attempt in self.attempts],
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "unattended_policy_sha256": self.unattended_policy_sha256,
        }


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _state_path(log_dir: Path) -> Path:
    return log_dir / "pymo-migration-state.json"


def _lock_path(log_dir: Path) -> Path:
    return log_dir / "pymo-migration-state.lock"


def _prepare_log_dir(log_dir: Path, *, create: bool) -> None:
    if log_dir.is_symlink():
        raise MigrationCoordinatorError(
            "private log directory must not be a symbolic link"
        )
    if create:
        try:
            log_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        except OSError as error:
            raise MigrationCoordinatorError(
                "private log directory could not be created"
            ) from error
    if not log_dir.is_dir():
        raise MigrationCoordinatorError("private log directory does not exist")


@contextmanager
def _state_lock(log_dir: Path, *, create: bool = True) -> Iterator[None]:
    flags = os.O_RDWR | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    if create:
        flags |= os.O_CREAT
    try:
        descriptor = os.open(_lock_path(log_dir), flags, 0o600)
    except OSError as error:
        raise MigrationCoordinatorError("migration state lock is unsafe") from error
    try:
        lock_state = os.fstat(descriptor)
        if not stat.S_ISREG(lock_state.st_mode):
            raise MigrationCoordinatorError(
                "migration state lock is not a regular file"
            )
        if lock_state.st_nlink != 1 or lock_state.st_mode & 0o077:
            raise MigrationCoordinatorError("migration state lock is not private")
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise MigrationCoordinatorError(
                "another migration coordinator is using this private log directory"
            ) from error
        yield
    finally:
        os.close(descriptor)


def _read_regular_file(path: Path) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as error:
        raise MigrationCoordinatorError(
            "migration restart state cannot be read"
        ) from error
    try:
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            raise MigrationCoordinatorError(
                "migration restart state is not a regular file"
            )
        if metadata.st_nlink != 1 or metadata.st_mode & 0o077:
            raise MigrationCoordinatorError("migration restart state is not private")
        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = os.read(descriptor, 65536)
            if not chunk:
                break
            total += len(chunk)
            if total > 16 * 1024 * 1024:
                raise MigrationCoordinatorError("migration restart state is too large")
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        os.close(descriptor)


def _write_state(path: Path, state: MigrationState) -> None:
    payload = (
        json.dumps(state.as_json(), sort_keys=True, separators=(",", ":")).encode(
            "utf-8"
        )
        + b"\n"
    )
    if state.private_io is not None:
        state.private_io.replace_state(path, payload)
        return
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor: int | None = None
    try:
        descriptor = os.open(temporary, flags, 0o600)
        view = memoryview(payload)
        while view:
            written = os.write(descriptor, view)
            if written == 0:
                raise OSError("short migration state write")
            view = view[written:]
        os.fsync(descriptor)
        os.close(descriptor)
        descriptor = None
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    except OSError as error:
        raise MigrationCoordinatorError(
            "migration restart state could not be saved"
        ) from error
    finally:
        if descriptor is not None:
            os.close(descriptor)
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def _require_bool(value: object, field: str) -> bool:
    if type(value) is not bool:
        raise MigrationCoordinatorError(f"migration restart state has invalid {field}")
    return value


def _require_optional_int(value: object, field: str) -> int | None:
    if value is not None and (type(value) is not int or value <= 0):
        raise MigrationCoordinatorError(f"migration restart state has invalid {field}")
    return value


def _require_optional_str(value: object, field: str) -> str | None:
    if value is not None and (not isinstance(value, str) or not value):
        raise MigrationCoordinatorError(f"migration restart state has invalid {field}")
    return value


def _require_optional_sha256(value: object, field: str) -> str | None:
    result = _require_optional_str(value, field)
    if result is not None and (
        len(result) != 64
        or any(character not in "0123456789abcdef" for character in result)
    ):
        raise MigrationCoordinatorError(f"migration restart state has invalid {field}")
    return result


def _require_absolute_optional_path(value: object, field: str) -> str | None:
    result = _require_optional_str(value, field)
    if result is not None and not Path(result).is_absolute():
        raise MigrationCoordinatorError(
            f"migration restart state has non-absolute {field}"
        )
    return result


def _require_timestamp(value: object, field: str) -> str:
    if not isinstance(value, str) or not value:
        raise MigrationCoordinatorError(f"migration restart state has invalid {field}")
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as error:
        raise MigrationCoordinatorError(
            f"migration restart state has invalid {field}"
        ) from error
    if parsed.tzinfo is None:
        raise MigrationCoordinatorError(
            f"migration restart state has timezone-free {field}"
        )
    return value


def _options_from_json(value: object) -> CoordinatorOptions:
    expected = {
        "verbose",
        "quiet",
        "console_log_level",
        "file_log_level",
        "timestamps",
        "config",
        "show_ignored",
        "show_files",
        "ffmpeg",
        "ffprobe",
        "decode_timeout",
        "workers",
        "no_cache",
        "quarantine_destination",
        "quarantine_copy_reserve_bytes",
    }
    if not isinstance(value, dict) or set(value) != expected:
        raise MigrationCoordinatorError("migration restart options are malformed")
    options = CoordinatorOptions(
        verbose=_require_bool(value["verbose"], "verbose"),
        quiet=_require_bool(value["quiet"], "quiet"),
        console_log_level=_require_optional_str(
            value["console_log_level"], "console log level"
        ),
        file_log_level=_require_optional_str(value["file_log_level"], "file log level"),
        timestamps=_require_bool(value["timestamps"], "timestamps"),
        config=_require_absolute_optional_path(value["config"], "config"),
        show_ignored=_require_bool(value["show_ignored"], "show_ignored"),
        show_files=_require_bool(value["show_files"], "show_files"),
        ffmpeg=_require_absolute_optional_path(value["ffmpeg"], "ffmpeg"),
        ffprobe=_require_absolute_optional_path(value["ffprobe"], "ffprobe"),
        decode_timeout=_require_optional_int(value["decode_timeout"], "decode_timeout"),
        workers=_require_optional_int(value["workers"], "workers"),
        no_cache=_require_bool(value["no_cache"], "no_cache"),
        quarantine_destination=_require_absolute_optional_path(
            value["quarantine_destination"], "quarantine destination"
        ),
    )
    reserve = value["quarantine_copy_reserve_bytes"]
    if reserve is not None and (
        type(reserve) is not int
        or reserve < 0
        or options.quarantine_destination is None
    ):
        raise MigrationCoordinatorError("invalid retained-copy options")
    options = replace(options, quarantine_copy_reserve_bytes=reserve)
    if options.verbose and options.quiet:
        raise MigrationCoordinatorError("migration restart output options conflict")
    allowed_log_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
    if options.console_log_level is not None and (
        options.verbose
        or options.quiet
        or options.console_log_level not in allowed_log_levels
    ):
        raise MigrationCoordinatorError(
            "migration restart console logging level is invalid"
        )
    if (
        options.file_log_level is not None
        and options.file_log_level not in allowed_log_levels
    ):
        raise MigrationCoordinatorError(
            "migration restart file logging level is invalid"
        )
    if options.workers is not None and options.workers > 32:
        raise MigrationCoordinatorError("migration restart workers are out of range")
    return options


def _attempt_from_json(value: object) -> Attempt:
    expected = {
        "stage",
        "action",
        "exit_status",
        "completed_at",
        "log_file",
        "apply",
        "duration_milliseconds",
        "outcome_file",
    }
    if not isinstance(value, dict) or set(value) != expected:
        raise MigrationCoordinatorError("migration restart attempt is malformed")
    stage = value["stage"]
    action = value["action"]
    exit_status = value["exit_status"]
    completed_at = value["completed_at"]
    if not isinstance(stage, str) or not stage:
        raise MigrationCoordinatorError("migration restart attempt has invalid stage")
    if action not in {
        "run",
        "acknowledge-status",
        "acknowledge-review",
        "confirm-quarantine",
        "retain-dups",
        "quarantine-preview",
        "quarantine-apply",
        "signoff",
    }:
        raise MigrationCoordinatorError("migration restart attempt has invalid action")
    if type(exit_status) is not int or not 0 <= exit_status <= 255:
        raise MigrationCoordinatorError("migration restart attempt has invalid status")
    completed_at = _require_timestamp(completed_at, "attempt timestamp")
    log_file = _require_optional_str(value["log_file"], "attempt log file")
    if log_file is not None and (
        Path(log_file).name != log_file or not log_file.endswith(".log")
    ):
        raise MigrationCoordinatorError("migration restart attempt has unsafe log file")
    apply = _require_bool(value["apply"], "attempt apply flag")
    duration = value["duration_milliseconds"]
    if isinstance(duration, bool) or not isinstance(duration, int) or duration < 0:
        raise MigrationCoordinatorError(
            "migration restart attempt has invalid duration"
        )
    outcome_file = _require_optional_str(value["outcome_file"], "attempt outcome file")
    if outcome_file is not None and (
        Path(outcome_file).name != outcome_file
        or not outcome_file.endswith(".outcome.json")
        or log_file is None
        or outcome_file != f"{log_file[:-4]}.outcome.json"
    ):
        raise MigrationCoordinatorError(
            "migration restart attempt has unsafe outcome file"
        )
    child_actions = {"run", "quarantine-preview", "quarantine-apply"}
    if action not in child_actions and (duration != 0 or outcome_file is not None):
        raise MigrationCoordinatorError(
            "migration restart bookkeeping attempt has child result fields"
        )
    return Attempt(
        stage,
        action,
        exit_status,
        completed_at,
        log_file,
        apply,
        duration,
        outcome_file,
    )


def _validate_attempt_order(attempts: tuple[Attempt, ...], next_stage: int) -> None:
    stages = _stages()
    expected = 0
    previous: Attempt | None = None
    validation_stages = {
        "baseline-validation",
        "working-validation",
        "final-working-validation",
    }
    for attempt_index, attempt in enumerate(attempts):
        completed_stage = stages[expected - 1] if expected else None
        if attempt.action == "acknowledge-review":
            if (
                completed_stage is None
                or completed_stage.identifier not in validation_stages
                or attempt.stage != completed_stage.identifier
                or attempt.exit_status != 0
                or previous is None
                or previous.stage != completed_stage.identifier
                or previous.action != "run"
                or previous.exit_status != 0
                or attempt.log_file is not None
                or attempt.apply
            ):
                raise MigrationCoordinatorError(
                    "migration validation review acknowledgement is invalid"
                )
            previous = attempt
            continue
        if attempt.action == "signoff":
            if (
                expected != len(stages)
                or attempt.stage != stages[-1].identifier
                or attempt.exit_status != 0
                or previous is None
                or previous.stage != stages[-1].identifier
                or previous.action != "run"
                or previous.exit_status != 0
                or attempt.log_file is not None
                or attempt.apply
            ):
                raise MigrationCoordinatorError(
                    "migration final sign-off acknowledgement is invalid"
                )
            previous = attempt
            continue
        if expected >= len(stages) or attempt.stage != stages[expected].identifier:
            raise MigrationCoordinatorError(
                "migration restart attempts are out of order"
            )
        stage = stages[expected]
        if attempt.action == "run":
            outcome_required = attempt.exit_status == 0 or (
                stage.identifier in validation_stages and attempt.exit_status == 1
            )
            if (
                stage.mode == "checkpoint"
                or attempt.log_file is None
                or attempt.apply != (stage.mode == "apply")
                or (outcome_required and attempt.outcome_file is None)
            ):
                raise MigrationCoordinatorError(
                    "migration restart attempt is inconsistent"
                )
            if attempt.exit_status == 0:
                expected += 1
        elif attempt.action == "acknowledge-status":
            if (
                stage.identifier not in validation_stages
                or attempt.exit_status != 1
                or previous is None
                or previous.stage != stage.identifier
                or previous.action != "run"
                or previous.exit_status != 1
                or attempt.log_file is not None
                or attempt.apply
            ):
                raise MigrationCoordinatorError(
                    "migration status acknowledgement is invalid"
                )
            expected += 1
        elif attempt.action in {"quarantine-preview", "quarantine-apply"}:
            if (
                stage.identifier != "duplicate-disposition"
                or attempt.log_file is None
                or attempt.apply != (attempt.action == "quarantine-apply")
                or (attempt.exit_status == 0 and attempt.outcome_file is None)
            ):
                raise MigrationCoordinatorError(
                    "migration managed-quarantine attempt is invalid"
                )
            if attempt.action == "quarantine-apply":
                prior_preview = next(
                    (
                        item
                        for item in reversed(attempts[:attempt_index])
                        if item.stage == stage.identifier
                        and item.action == "quarantine-preview"
                        and item.exit_status == 0
                    ),
                    None,
                )
                if prior_preview is None:
                    raise MigrationCoordinatorError(
                        "migration managed quarantine has no reviewed preview"
                    )
            if attempt.exit_status == 0 and attempt.action == "quarantine-apply":
                expected += 1
        else:
            if (
                stage.mode != "checkpoint"
                or attempt.exit_status != 0
                or attempt.log_file is not None
                or attempt.apply
            ):
                raise MigrationCoordinatorError(
                    "migration duplicate disposition is invalid"
                )
            expected += 1
        previous = attempt
    if expected != next_stage:
        raise MigrationCoordinatorError(
            "migration restart stage does not match its history"
        )


def _load_state(path: Path, *, private_io: PrivateIO | None = None) -> MigrationState:
    try:
        value = json.loads(
            private_io.read(path) if private_io else _read_regular_file(path),
            object_pairs_hook=unique_record,
        )
    except ValueError as error:
        raise MigrationCoordinatorError(
            "migration restart state is malformed"
        ) from error
    expected = {
        "schema_version",
        "tool_version",
        "baseline",
        "working",
        "options",
        "next_stage",
        "attempts",
        "created_at",
        "updated_at",
        "unattended_policy_sha256",
    }
    if not isinstance(value, dict) or set(value) != expected:
        raise MigrationCoordinatorError("migration restart state is malformed")
    if (
        type(value["schema_version"]) is not int
        or value["schema_version"] != MIGRATION_STATE_SCHEMA_VERSION
    ):
        raise MigrationCoordinatorError("migration restart state schema is unsupported")
    tool_version = _require_optional_str(value["tool_version"], "tool version")
    baseline = _require_absolute_optional_path(value["baseline"], "baseline")
    working = _require_absolute_optional_path(value["working"], "working collection")
    next_stage = value["next_stage"]
    attempts_value = value["attempts"]
    created_at = value["created_at"]
    updated_at = value["updated_at"]
    unattended_policy_sha256 = _require_optional_sha256(
        value["unattended_policy_sha256"], "unattended policy digest"
    )
    if tool_version is None or baseline is None or working is None:
        raise MigrationCoordinatorError("migration restart roots are malformed")
    if type(next_stage) is not int or not 0 <= next_stage <= len(_stages()):
        raise MigrationCoordinatorError("migration restart stage is invalid")
    if not isinstance(attempts_value, list):
        raise MigrationCoordinatorError("migration restart attempts are malformed")
    created_at = _require_timestamp(created_at, "creation time")
    updated_at = _require_timestamp(updated_at, "update time")
    attempts = tuple(_attempt_from_json(item) for item in attempts_value)
    _validate_attempt_order(attempts, next_stage)
    return MigrationState(
        tool_version=tool_version,
        baseline=Path(baseline),
        working=Path(working),
        options=_options_from_json(value["options"]),
        next_stage=next_stage,
        attempts=attempts,
        created_at=created_at,
        updated_at=updated_at,
        unattended_policy_sha256=unattended_policy_sha256,
        private_io=private_io,
    )


def _updated_state(
    state: MigrationState, attempt: Attempt, *, advance: bool
) -> MigrationState:
    return MigrationState(
        tool_version=state.tool_version,
        baseline=state.baseline,
        working=state.working,
        options=state.options,
        next_stage=state.next_stage + int(advance),
        attempts=(*state.attempts, attempt),
        created_at=state.created_at,
        updated_at=_now(),
        unattended_policy_sha256=state.unattended_policy_sha256,
        private_io=state.private_io,
    )
