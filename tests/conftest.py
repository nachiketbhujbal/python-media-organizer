from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = PROJECT_ROOT / "src"

SCRIPT_COMMANDS = {
    "scan.py": "scan",
    "validate.py": "validate",
    "correct_extensions.py": "correct-extensions",
    "organize_media.py": "organize",
    "rename_media.py": "rename",
    "find_image_duplicates.py": "find-image-duplicates",
    "find_video_duplicates.py": "find-video-duplicates",
}


@pytest.fixture
def cross_device_dir(tmp_path: Path) -> Iterator[Path]:
    """Use a fresh private directory on the test volume for each copy."""
    configured = os.environ.get("PYMO_TEST_CROSS_DEVICE_ROOT")
    parent = Path(configured if configured is not None else "/dev/shm")
    if not parent.is_dir() or parent.stat().st_dev == tmp_path.stat().st_dev:
        if configured is not None:
            pytest.fail("configured test storage must be a distinct filesystem")
        pytest.skip("a distinct writable filesystem is required")
    with tempfile.TemporaryDirectory(prefix="pymo-synthetic-", dir=parent) as directory:
        yield Path(directory)


@pytest.fixture
def run_script():
    def run(name: str, *arguments: object) -> subprocess.CompletedProcess[str]:
        environment = os.environ.copy()
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        environment["PYTHONPATH"] = str(SOURCE_ROOT)
        command = SCRIPT_COMMANDS[name]
        return subprocess.run(
            [
                sys.executable,
                "-m",
                "pymo",
                command,
                *(str(item) for item in arguments),
            ],
            cwd=PROJECT_ROOT,
            env=environment,
            text=True,
            capture_output=True,
            timeout=60,
            check=False,
        )

    return run
