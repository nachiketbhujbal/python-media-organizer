"""Read-only private lock and artifact checks shared by recovery and reporting."""

from __future__ import annotations

import fcntl
import os
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from pymo.migration.coordinator_state import MigrationState, _state_path
from pymo.migration.policy_files import _pinned_private_parent
from pymo.migration.private_io import PrivateIO
from pymo.migration.queue_manifest import Endpoint, QueuePlanningError
from pymo.migration.unattended_binding import unattended_policy_binding_path


@contextmanager
def _existing_lock(directory: Endpoint) -> Iterator[PrivateIO]:
    """Hold the original existing lock without creating any private entry."""
    path = directory.path / "pymo-migration-state.lock"
    with _pinned_private_parent(path, directory.ancestry) as (parent, name, _):
        descriptor = os.open(
            name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent
        )
        try:
            value = os.fstat(descriptor)
            binding = PrivateIO(
                directory.path, directory.ancestry, (value.st_dev, value.st_ino)
            )
            binding.require_current()
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            binding.require_current()
            yield binding
            binding.require_current()
        finally:
            os.close(descriptor)


def _storage(binding: PrivateIO) -> dict[str, tuple[int, ...]]:
    """Exhaustively pin all entries, including unreferenced child/scratch files."""
    with binding.pinned(_state_path(binding.directory)) as (parent, _, _):
        names = os.listdir(parent)
        result: dict[str, tuple[int, ...]] = {}
        for name in names:
            value = os.stat(name, dir_fd=parent, follow_symlinks=False)
            if (
                not stat.S_ISREG(value.st_mode)
                or value.st_nlink != 1
                or value.st_mode & 0o077
                or value.st_uid != os.getuid()
            ):
                raise QueuePlanningError("unsafe recovery artifact")
            result[name] = (
                value.st_dev,
                value.st_ino,
                value.st_mode,
                value.st_nlink,
                value.st_size,
                value.st_mtime_ns,
                value.st_ctime_ns,
            )
        if set(os.listdir(parent)) != set(names):
            raise QueuePlanningError("recovery artifact namespace changed")
        return result


def _require_artifacts(
    state: MigrationState, files: dict[str, tuple[int, ...]]
) -> None:
    expected = {
        "pymo-migration-state.json",
        "pymo-migration-state.lock",
        unattended_policy_binding_path(Path("/")).name,
    }
    children = []
    for attempt in state.attempts:
        for name in (attempt.log_file, attempt.outcome_file):
            if name is not None:
                children.append(name)
    if len(children) != len(set(children)) or set(files) != expected | set(children):
        raise QueuePlanningError(
            "incomplete or unreferenced recovery artifacts require review"
        )
