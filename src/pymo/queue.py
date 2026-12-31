"""Plan, execute, resume or report on a queue of approved migrations."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from pymo.logging_config import emit as print
from pymo.migration.queue_plan import build_queue_plan
from pymo.migration.queue_recovery import resume_queue
from pymo.migration.queue_report import build_queue_report, report_lines
from pymo.migration.queue_run import run_queue


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    plan = actions.add_parser(
        "plan", help="validate declarations; write and execute nothing"
    )
    plan.add_argument("manifest", type=Path)
    plan.add_argument(
        "--json", action="store_true", help="emit path-private planning schema 1"
    )
    run = actions.add_parser("run", help="preview, or execute new jobs with --apply")
    run.add_argument("manifest", type=Path)
    run.add_argument(
        "--apply", action="store_true", help="execute approved jobs in order"
    )
    resume = actions.add_parser(
        "resume", help="preview recovery, or continue with --apply"
    )
    resume.add_argument("manifest", type=Path)
    resume.add_argument("--apply", action="store_true")
    resume.add_argument(
        "--job", type=int, help="select only this one-based job ordinal"
    )
    resume.add_argument(
        "--retry-job",
        type=int,
        action="append",
        default=[],
        help="explicitly retry this job's failed read or preview",
    )
    report = actions.add_parser(
        "report",
        allow_abbrev=False,
        help="summarize saved job outcomes without running any work",
    )
    report.add_argument("manifest", type=Path)
    report.add_argument(
        "--json", action="store_true", help="emit path-private queue report schema 1"
    )
    args = parser.parse_args(argv)
    if args.action == "report":
        try:
            result = build_queue_report(args.manifest)
            if args.json:
                sys.stdout.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
            else:
                for line in report_lines(result):
                    print(line)
            return 0 if result["status"] == "signed-off" else 1
        except (
            OSError,
            ValueError,
            RuntimeError,
            TypeError,
            RecursionError,
            OverflowError,
        ):
            print(
                "Queue report unavailable. Check declarations, locks and private job records.",
                file=sys.stderr,
            )
            return 2
    if args.action == "resume":
        return resume_queue(
            args.manifest,
            apply=args.apply,
            selected=args.job,
            retries=tuple(args.retry_job),
        )
    if args.action == "run" and args.apply:
        return run_queue(args.manifest)

    try:
        result = build_queue_plan(args.manifest)
    except (OSError, ValueError, RuntimeError, RecursionError):
        print(
            "Queue planning stopped safely: malformed, conflicting, changed or unsafe declarations. No job started.",
            file=sys.stderr,
        )
        return 2
    if getattr(args, "json", False):
        sys.stdout.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    else:
        print(
            f"Queue plan validated: {len(result['jobs'])} jobs in declared sequential order; no job started."
        )
        for job in result["jobs"]:
            print(
                f"Job {job['ordinal']}: {job['disposition']}; {job['policy_kind']} policy; cache {job['cache']}."
            )
            for step in job["steps"]:
                decision = f"; decision {step['decision']}" if step["decision"] else ""
                print(f"  {step['stage']}: {step['mode']}{decision}")
            if job["human_external_quarantine_required"]:
                print(
                    "  Human-managed external quarantine remains a required checkpoint."
                )
        print(
            "Planning checked declarations only. Media evidence and capacity were not checked; destinations are not reserved."
        )
        print(
            "Future execution must revalidate bindings and fresh evidence. No authority, sign-off or storage reclamation was created."
        )
    return 0
