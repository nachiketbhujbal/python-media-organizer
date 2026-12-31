"""Historical, read-only summaries of explicitly declared migration jobs."""

from __future__ import annotations

from contextlib import ExitStack
from pathlib import Path
from typing import Any

from pymo.migration.coordinator_state import (
    Attempt,
    MigrationState,
    _load_state,
    _state_path,
)
from pymo.migration.preauthorization import apply_preview_stage
from pymo.migration.private_io import PrivateIO
from pymo.migration.queue_manifest import QueuePlanningError
from pymo.migration.queue_plan import BoundJob, bind_queue
from pymo.migration.queue_records import _existing_lock, _require_artifacts, _storage
from pymo.migration.synopsis import _outcomes, project_report
from pymo.migration.unattended_binding import require_unattended_policy_binding

# Public queue outcome contract, independent of plan and migration report schemas.
QUEUE_REPORT_SCHEMA_VERSION = 1


def _check_decisions(
    job: BoundJob, state: MigrationState, values: list[tuple[Attempt, dict[str, Any]]]
) -> None:
    """Check only decisions already taken, using their preceding evidence."""
    policy = job.policy
    records = {a.outcome_file: value for a, value in values}
    evidence: dict[str, dict[str, Any]] = {}

    def require(stage: str) -> dict[str, Any]:
        if stage not in evidence:
            raise QueuePlanningError("missing decision evidence")
        return evidence[stage]

    for attempt in state.attempts:
        action = attempt.action
        stage = attempt.stage
        observed = records.get(attempt.outcome_file)
        if action == "run":
            if observed is not None:
                evidence[stage] = observed
            if attempt.apply:
                preview = require(apply_preview_stage(stage))
                policy.require_checkpoint(stage, preview)
                if attempt.exit_status == 0:
                    # Cache activity and actual directory cleanup can vary.
                    expected = preview["data"]
                    actual = require(stage)["data"]
                    if any(
                        actual[key] != value
                        for key, value in expected.items()
                        if key not in {"cache", "directories_removed"}
                    ):
                        raise QueuePlanningError(
                            "applied decisions differ from preview"
                        )
        elif action in {"acknowledge-review", "acknowledge-status"}:
            policy.require_checkpoint(stage, require(stage))
        elif action == "signoff":
            policy.require_checkpoint("final-signoff", require(stage))
        elif stage == "duplicate-disposition":
            decision = policy.require_checkpoint(
                stage, require("without-dups-simulation")
            )
            if action in {"quarantine-preview", "quarantine-apply"}:
                if decision != "quarantine-dups":
                    raise QueuePlanningError("unexpected managed disposition")
                if observed is not None:
                    evidence[action] = observed
                if action == "quarantine-apply":
                    policy.require_quarantine_plan(require("quarantine-preview"))
                    if attempt.exit_status == 0:
                        policy.require_quarantine_plan(require(action))
            elif decision != action:
                raise QueuePlanningError("recorded disposition differs from policy")


def _project(job: BoundJob, binding: PrivateIO) -> dict[str, Any]:
    directory = binding.directory
    state = _load_state(_state_path(directory), private_io=binding)
    job.policy.require_binding(state)
    require_unattended_policy_binding(directory, state, job.policy)
    _require_artifacts(state, _storage(binding))
    values = _outcomes(directory, state)
    _check_decisions(job, state, values)
    return project_report(state, values)


def _row(ordinal: int, report: dict[str, Any] | None) -> dict[str, Any]:
    if report is None:
        return {"ordinal": ordinal, "status": "not-started", "report": None}
    workflow = report["workflow"]
    status = workflow["status"]
    if status == "complete":
        status = "signed-off" if workflow["human_signoff_recorded"] else "unsigned"
    return {"ordinal": ordinal, "status": status, "report": report}


def _summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    counts = {
        name: sum(row["status"] == name for row in rows)
        for name in ("not-started", "pending", "stopped", "unsigned", "signed-off")
    }
    reports = [row["report"] for row in rows if row["report"] is not None]
    storage = [item["exact_duplicates"]["review_storage"] for item in reports]
    work = [item["observed_child_work"] for item in reports]
    return {
        "schema_version": QUEUE_REPORT_SCHEMA_VERSION,
        "kind": "queue-report",
        "status": (
            "stopped"
            if counts["stopped"]
            else "signed-off" if counts["signed-off"] == len(rows) else "incomplete"
        ),
        "counts": counts,
        "totals": {
            "jobs": len(rows),
            "child_attempts": sum(item["attempts"] for item in work),
            "child_duration_milliseconds": sum(
                item["duration_milliseconds"] for item in work
            ),
            "review_files": sum(item["files"] for item in storage),
            "review_bytes": sum(item["bytes"] for item in storage),
            "status_one_validations_acknowledged": sum(
                item["workflow"]["status_one_validations_acknowledged"]
                for item in reports
            ),
        },
        "scope": {
            "basis": "recorded-job-outcomes",
            "fresh_evidence": False,
            "deletion_authority": False,
            "physical_storage_reclaimed": False,
        },
        "jobs": rows,
    }


def build_queue_report(path: Path) -> dict[str, Any]:
    """Validate a whole locked snapshot before returning any public rows."""
    queue = bind_queue(path, recovery=True)
    with ExitStack() as locks:
        bindings = {
            n: locks.enter_context(_existing_lock(job.endpoints[2]))
            for n, job in enumerate(queue.jobs)
            if not job.endpoints[2].missing
        }
        snapshots = {n: _storage(binding) for n, binding in bindings.items()}
        reports = {
            n: _project(queue.jobs[n], binding) for n, binding in bindings.items()
        }
        result = _summarize(
            [_row(n + 1, reports.get(n)) for n in range(len(queue.jobs))]
        )
        for n, binding in bindings.items():
            if _project(queue.jobs[n], binding) != reports[n]:
                raise QueuePlanningError("recorded outcomes changed")
        queue.require_current()
        # Unlike execution, reporting allows no new leaves, including quarantine.
        for job in queue.jobs:
            for endpoint in (*job.endpoints[2:], *job.controls):
                endpoint.require_current()
        for n, binding in bindings.items():
            if _storage(binding) != snapshots[n]:
                raise QueuePlanningError("private records changed during reporting")
    return result


def report_lines(result: dict[str, Any]) -> list[str]:
    counts = result["counts"]
    totals = result["totals"]
    lines = [
        f"Recorded queue status {result['status']} across {totals['jobs']} jobs.",
        f"{counts['signed-off']} signed off, {counts['unsigned']} awaiting sign-off, "
        f"{counts['stopped']} stopped, {counts['pending']} pending, "
        f"{counts['not-started']} not started.",
    ]
    for row in result["jobs"]:
        label = f"Job {row['ordinal']} {row['status']}"
        report = row["report"]
        if report is None:
            lines.append(f"{label} (no saved state).")
            continue
        workflow = report["workflow"]
        if row["status"] == "stopped":
            label += f" at {workflow['stopped_stage']} (exit {workflow['latest_exit_status']})"
        elif row["status"] == "pending":
            label += f" before {workflow['next_stage']}"
        storage = report["exact_duplicates"]["review_storage"]
        lines.append(
            f"{label}. Review storage {storage['state']}, {storage['files']} files, {storage['bytes']} bytes."
        )
        preservation = report["preservation"]
        if preservation is not None:
            lines.append(
                f"  Last recorded check ({preservation['result_kind']}) was {preservation['verdict']}."
            )
        for key, health in report["health"].items():
            if health and (health["errors"] or health["warning_only"]):
                lines.append(
                    f"  {key.replace('_', ' ')} had {health['errors']} errors and {health['warning_only']} warning-only files."
                )
    lines.extend(
        [
            f"Recorded child work included {totals['child_attempts']} attempts over {totals['child_duration_milliseconds']} ms.",
            f"Recorded review totals include {totals['review_files']} files and {totals['review_bytes']} logical bytes.",
            f"Validation acknowledgements with findings total {totals['status_one_validations_acknowledged']}.",
            "Historical results only. No fresh preservation check, space reclamation or deletion authority.",
        ]
    )
    return lines
