from __future__ import annotations

import fcntl
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_queue_planning import job, run, save_manifest, snapshot, write
from test_queue_recovery import managed_fixture, pause

from pymo import migrate, queue
from pymo.migration import queue_report
from pymo.migration.coordinator_state import _load_state, _state_path
from pymo.migration.policy_acceptance import receipt_path
from pymo.migration.unattended_binding import unattended_policy_binding_path


def test_empty_history_is_not_success_or_implicit_execution(tmp_path):
    manifest = save_manifest(
        tmp_path, [job(tmp_path, 1, authored=True), job(tmp_path, 2)]
    )
    before = snapshot(tmp_path)
    result = run("queue", "report", manifest, "--json")
    assert result.returncode == 1 and not result.stderr
    data = json.loads(result.stdout)
    assert data["schema_version"] == 1 and data["kind"] == "queue-report"
    assert data["status"] == "incomplete"
    assert data["counts"]["not-started"] == data["totals"]["jobs"] == 2
    assert data["jobs"] == [
        {"ordinal": n, "status": "not-started", "report": None} for n in (1, 2)
    ]
    assert data["totals"]["child_attempts"] == 0
    assert (
        not data["scope"]["fresh_evidence"] and not data["scope"]["deletion_authority"]
    )
    assert not data["scope"]["physical_storage_reclaimed"]
    assert snapshot(tmp_path) == before


def test_mixed_queue_exposes_stopped_and_absent_alongside_signed_off(
    tmp_path, monkeypatch
):
    entries = [job(tmp_path, n, authored=n == 1) for n in (1, 2, 3)]
    manifest = save_manifest(tmp_path, entries)
    (Path(entries[1]["baseline"]["path"]) / "private-name.jpg").write_bytes(b"")
    assert run("queue", "run", manifest, "--apply").returncode == 1
    first = Path(entries[0]["state_directory"])
    # Historical reporting must neither inspect new collection bytes nor claim freshness.
    (Path(entries[0]["working"]["path"]) / "new.bin").write_bytes(b"later")
    before = snapshot(tmp_path)
    args = ["queue", "report", manifest]
    result = run(*args, "--json")
    assert result.returncode == 1 and not result.stderr
    assert result.stdout == run("--visibility", "full", *args, "--json").stdout
    data = json.loads(result.stdout)
    assert data["status"] == "stopped"
    assert data["counts"] == {
        "not-started": 1,
        "stopped": 1,
        "pending": 0,
        "signed-off": 1,
        "unsigned": 0,
    }
    rows = data["jobs"]
    assert [row["status"] for row in rows] == ["signed-off", "stopped", "not-started"]
    assert rows[0]["report"] == json.loads(
        run("migrate", "--resume", first, "--json").stdout
    )
    assert rows[1]["report"]["workflow"]["latest_exit_status"] == 1
    assert rows[1]["report"]["health"]["baseline"]["errors"] == 1
    human = run("--no-timestamps", *args)
    assert human.returncode == 1
    assert "Job 2 stopped at baseline-validation (exit 1)" in human.stdout
    assert "Job 3 not-started" in human.stdout and "Historical" in human.stdout
    for private in (
        str(tmp_path),
        "private-name",
        "policy-1",
        "state-1",
        "collection-1",
        entries[0]["policy"]["sha256"],
    ):
        assert private not in human.stdout + human.stderr + result.stdout
    assert snapshot(tmp_path) == before


def test_pending_unsigned_then_signed_off(tmp_path, monkeypatch):
    entries, manifest = pause(tmp_path, monkeypatch, stage=21, count=1, authored=True)
    args = ["queue", "report", manifest, "--json"]
    result = run(*args)
    assert result.returncode == 1
    row = json.loads(result.stdout)["jobs"][0]
    assert row["status"] == "pending"
    assert row["report"]["preservation"]["result_kind"] == "simulated"
    assert run("queue", "resume", manifest, "--apply").returncode == 0
    directory = Path(entries[0]["state_directory"])
    before = snapshot(tmp_path)
    result = run(*args)
    assert result.returncode == 0, result.stderr
    assert snapshot(tmp_path) == before
    data = json.loads(result.stdout)
    assert data["status"] == "signed-off"
    assert data["jobs"][0]["report"]["preservation"]["result_kind"] == "observed"
    state = json.loads(_state_path(directory).read_bytes())
    assert state["attempts"].pop()["action"] == "signoff"
    write(_state_path(directory), state)
    before = snapshot(tmp_path)
    result = run(*args)
    assert result.returncode == 1
    data = json.loads(result.stdout)
    assert data["counts"]["unsigned"] == 1 and data["status"] == "incomplete"
    assert snapshot(tmp_path) == before


def test_failed_child_without_outcome_is_reported_and_retry_counted(
    tmp_path, monkeypatch
):
    manifest = save_manifest(tmp_path, [job(tmp_path, 1)])
    with monkeypatch.context() as patch:
        patch.setattr(
            migrate.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=127)
        )
        assert queue.main(["run", str(manifest), "--apply"]) == 127
    result = run("queue", "report", manifest, "--json")
    assert result.returncode == 1
    row = json.loads(result.stdout)["jobs"][0]
    assert (
        row["status"] == "stopped"
        and row["report"]["workflow"]["latest_exit_status"] == 127
    )
    assert row["report"]["preservation"] is None
    assert run("queue", "resume", manifest, "--retry-job", 1, "--apply").returncode == 0
    result = run("queue", "report", manifest, "--json")
    assert result.returncode == 0
    assert json.loads(result.stdout)["totals"]["child_attempts"] == len(
        migrate._stages()
    )


@pytest.mark.parametrize(
    "change",
    [
        "orphan",
        "state",
        "outcome",
        "binding",
        "lock",
        "receipt",
        "busy",
        "duplicate-state",
        "duplicate-outcome",
        "wrong-policy",
    ],
)
def test_unsafe_later_job_never_prints_a_partial_report(tmp_path, monkeypatch, change):
    entries, _ = pause(tmp_path, monkeypatch, stage=1, authored=True)
    manifest = save_manifest(tmp_path, entries[::-1])
    directory = Path(entries[0]["state_directory"])
    state = _state_path(directory)
    lock = directory / "pymo-migration-state.lock"
    outcome = directory / _load_state(state).attempts[0].outcome_file
    with lock.open("rb") as handle:
        if change == "busy":
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        elif change == "orphan":
            write(directory / "unrecorded.log", {})
        elif change.startswith("duplicate-"):
            target = state if change == "duplicate-state" else outcome
            target.write_bytes(
                b'{"schema_version": 999,' + target.read_bytes().lstrip()[1:]
            )
        elif change == "wrong-policy":
            data = json.loads(state.read_bytes())
            data["unattended_policy_sha256"] = "0" * 64
            write(state, data)
        else:
            target = {
                "state": state,
                "outcome": outcome,
                "binding": unattended_policy_binding_path(directory),
                "lock": lock,
                "receipt": receipt_path(Path(entries[0]["policy"]["path"])),
            }[change]
            target.rename(tmp_path / "displaced")
        before = snapshot(tmp_path)
        result = run("queue", "report", manifest, "--json")
        assert result.returncode == 2 and not result.stdout
        assert "unavailable" in result.stderr and str(tmp_path) not in result.stderr
        assert snapshot(tmp_path) == before


@pytest.mark.parametrize(
    "change",
    [
        "manifest",
        "root",
        "later-state",
        "policy",
        "receipt",
        "log",
        "outcome",
        "lock",
        "state-dir",
    ],
)
def test_late_changes_invalidate_the_whole_report(
    tmp_path, monkeypatch, capsys, change
):
    entries, manifest = pause(tmp_path, monkeypatch, stage=1, authored=True)
    capsys.readouterr()
    directory = Path(entries[0]["state_directory"])
    attempt = _load_state(_state_path(directory)).attempts[0]
    policy = Path(entries[0]["policy"]["path"])
    original = queue_report._summarize

    def substitute(rows):
        result = original(rows)
        if change == "later-state":
            Path(entries[1]["state_directory"]).mkdir(mode=0o700)
        else:
            path = {
                "manifest": manifest,
                "root": Path(entries[0]["working"]["path"]),
                "policy": policy,
                "receipt": receipt_path(policy),
                "log": directory / attempt.log_file,
                "outcome": directory / attempt.outcome_file,
                "lock": directory / "pymo-migration-state.lock",
                "state-dir": directory,
            }[change]
            saved = tmp_path / "displaced"
            path.rename(saved)
            if saved.is_dir():
                path.mkdir(mode=0o700)
            else:
                path.write_bytes(saved.read_bytes())
                path.chmod(0o600)
        return result

    monkeypatch.setattr(queue_report, "_summarize", substitute)
    assert queue.main(["report", str(manifest), "--json"]) == 2
    assert not capsys.readouterr().out


def test_managed_history_does_not_reinspect_the_retained_tree(tmp_path):
    _, manifest, destination = managed_fixture(tmp_path)
    assert run("queue", "resume", manifest, "--apply").returncode == 0
    (destination / "copy.bin").write_bytes(b"changed after execution")
    before = snapshot(tmp_path)
    result = run("queue", "report", manifest, "--json")
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert data["totals"]["review_bytes"] == 14
    assert data["totals"]["review_files"] == 1
    assert not data["scope"]["fresh_evidence"]
    assert snapshot(tmp_path) == before
    assert run("queue", "resume", manifest).returncode == 2


@pytest.mark.parametrize(
    "args",
    [["--apply"], ["--show-files"], ["--job", "1"], ["--retry-job", "1"], ["--js"]],
)
def test_report_rejects_action_or_disclosure_options(tmp_path, args):
    manifest = save_manifest(tmp_path, [job(tmp_path, 1)])
    before = snapshot(tmp_path)
    assert run("queue", "report", manifest, *args).returncode == 2
    assert snapshot(tmp_path) == before


def test_report_rejects_log_file(tmp_path):
    manifest = save_manifest(tmp_path, [job(tmp_path, 1)])
    before = snapshot(tmp_path)
    assert (
        run("--log-file", tmp_path / "log", "queue", "report", manifest).returncode == 2
    )
    assert snapshot(tmp_path) == before


@pytest.fixture(scope="module")
def signed_off_history(tmp_path_factory):
    """Run the real terminal stages once for reversible report-only checks."""
    root = tmp_path_factory.mktemp("signed-off")
    entry, manifest, _ = managed_fixture(root)
    assert run("queue", "resume", manifest, "--apply").returncode == 0
    return root, manifest, Path(entry["state_directory"])


@pytest.fixture
def signed_off_outcome(signed_off_history, stage, action):
    root, manifest, directory = signed_off_history
    state = _load_state(_state_path(directory))
    attempt = next(a for a in state.attempts if a.stage == stage and a.action == action)
    path = directory / attempt.outcome_file
    original = path.read_bytes()
    try:
        yield root, manifest, path
    finally:
        path.write_bytes(original)
        assert run("queue", "report", manifest, "--json").returncode == 0


@pytest.mark.parametrize(
    ("stage", "action", "field"),
    [
        ("duplicate-disposition", "quarantine-apply", "bytes"),
        ("duplicate-disposition", "quarantine-apply", "manifest_sha256"),
        ("rename-apply", "run", "decision_digest"),
        ("final-verification", "run", "destination_bytes"),
    ],
)
def test_signed_off_job_rejects_substituted_outcome(signed_off_outcome, field):
    tmp_path, manifest, path = signed_off_outcome
    record = json.loads(path.read_bytes())
    value = record["data"][field]
    record["data"][field] = (
        999
        if isinstance(value, int)
        else value[:-1] + ("b" if value[-1] == "a" else "a")
    )
    write(path, record)
    before = snapshot(tmp_path)
    result = run("queue", "report", manifest, "--json")
    assert result.returncode == 2 and not result.stdout
    assert snapshot(tmp_path) == before
