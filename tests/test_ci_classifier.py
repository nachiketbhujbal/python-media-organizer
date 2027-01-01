from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest


def _script(name: str = "classify_ci") -> ModuleType:
    path = Path(__file__).parents[1] / ".github" / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_documentation_scope_is_explicit_and_narrow() -> None:
    classifier = _script()

    assert (
        classifier.classify_paths(
            (
                "README.md",
                "SECURITY.md",
                "LICENSE",
                "docs/ROADMAP.md",
                ".github/ISSUE_TEMPLATE/bug.yml",
            )
        )
        == "docs"
    )


def test_executable_or_workflow_changes_require_full_scope() -> None:
    classifier = _script()

    assert classifier.classify_paths(("src/pymo/cli.py",)) == "full"
    assert classifier.classify_paths((".github/workflows/ci.yml",)) == "full"
    assert classifier.classify_paths(("docs/ROADMAP.md", "pyproject.toml")) == "full"


def test_empty_or_unsafe_classification_fails_closed() -> None:
    classifier = _script()

    assert classifier.classify_paths(()) == "full"
    assert not classifier.is_documentation_path("../README.md")
    assert not classifier.is_documentation_path("nested/README.md")


def test_failed_commit_comparison_writes_full_scope(tmp_path: Path) -> None:
    classifier = _script()
    output = tmp_path / "github-output"

    status = classifier.main(
        [
            "--repository",
            str(tmp_path),
            "--base",
            "missing-base",
            "--head",
            "missing-head",
            "--output",
            str(output),
        ]
    )

    assert status == 0
    assert output.read_text(encoding="utf-8") == "scope=full\n"


def test_workflow_keeps_one_unconditional_fail_closed_gate() -> None:
    root = Path(__file__).parents[1]
    workflow = (root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    release = (root / ".github" / "workflows" / "release.yml").read_text(
        encoding="utf-8"
    )

    assert "paths-ignore" not in workflow
    assert "name: quality-gate" in workflow
    assert "if: always()" in workflow
    assert 'git show "${TRUSTED_SHA}:.github/scripts/classify_ci.py"' in workflow
    assert "trusted classifier unavailable; requiring full scope" in workflow
    assert "quality (macos-latest)" in workflow
    assert 'git cat-file -t "$GITHUB_REF_NAME"' in release
    assert "git merge-base --is-ancestor" in release

    assert workflow.count("timeout-minutes: 20") == 3
    assert workflow.count("bash .github/scripts/test_ci.sh") == 3
    assert _script().classify_paths((".github/scripts/test_ci.sh",)) == "full"


def _junit_cases():
    return (
        '<testcase classname="tests.test_quarantine_copy" '
        'name="test_real_distinct_filesystem_copy" time="1.2"/>',
        '<testcase classname="tests.test_migrate" name="test_cross_filesystem_'
        'coordinator_preserves_source_and_reports_no_reclamation" time="3.4"/>',
    )


def test_test_summary_aggregates_without_case_details(tmp_path):
    report = tmp_path / "report.xml"
    first, second = _junit_cases()
    report.write_text(
        f"<testsuite>{first}{second}"
        '<testcase classname="test_migrate" name="private" time="2.0">'
        "<skipped/></testcase></testsuite>"
    )
    summary = _script("test_summary").summarize(report)
    assert "3 cases, 1 skipped" in summary and "private" not in summary
    assert "| `test_migrate` | 5.4 |" in summary


@pytest.mark.parametrize(
    "reason", ["missing", "duplicate", "skipped", "failure", "error"]
)
@pytest.mark.parametrize("index", [0, 1])
def test_both_real_device_tests_must_pass_once(tmp_path, reason, index):
    cases = list(_junit_cases())
    if reason == "missing":
        cases.pop(index)
    elif reason == "duplicate":
        cases.append(cases[index])
    else:
        cases[index] = cases[index].replace("/>", f"><{reason}/></testcase>")
    report = tmp_path / "report.xml"
    report.write_text(f"<testsuite>{''.join(cases)}</testsuite>")
    with pytest.raises(ValueError, match="cross-filesystem"):
        _script("test_summary").summarize(report)
