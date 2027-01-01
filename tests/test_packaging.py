from __future__ import annotations

import importlib.metadata
import importlib.resources
import tomllib
from pathlib import Path

import pymo

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_runtime_version_matches_installed_distribution() -> None:
    assert pymo.__version__ == importlib.metadata.version("python-media-organizer")


def test_project_uses_standard_vcs_versioning() -> None:
    with (PROJECT_ROOT / "pyproject.toml").open("rb") as project_file:
        configuration = tomllib.load(project_file)

    assert configuration["build-system"]["build-backend"] == "hatchling.build"
    assert configuration["project"]["dynamic"] == ["version"]
    assert "version" not in configuration["project"]
    assert configuration["tool"]["hatch"]["version"]["source"] == "vcs"


def test_packaged_default_configuration_is_available() -> None:
    default_config = importlib.resources.files("pymo").joinpath("default_config.toml")

    assert default_config.is_file()


def test_source_distribution_selects_only_public_project_roots() -> None:
    with (PROJECT_ROOT / "pyproject.toml").open("rb") as project_file:
        configuration = tomllib.load(project_file)
    patterns = configuration["tool"]["hatch"]["build"]["targets"]["sdist"]["include"]
    assert "/benchmarks/**/*.py" in patterns
    assert "/src/pymo/**/*.py" in patterns
    assert "/src/pymo/default_config.toml" in patterns
    for pattern in patterns:
        assert pattern.startswith("/")
        root = pattern[1:].split("/", 1)[0]
        assert root in {
            ".github",
            ".pre-commit-config.yaml",
            "CLAUDE.md",
            "LICENSE",
            "README.md",
            "SECURITY.md",
            "benchmarks",
            "docs",
            "pyproject.toml",
            "src",
            "tests",
        }
