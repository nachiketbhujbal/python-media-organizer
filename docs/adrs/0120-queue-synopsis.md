# ADR 0120 — Historical queue reports

- Status: Accepted
- Date: 2026-12-30

## Decision

Add `queue report MANIFEST [--json]` over existing private control records.
Use the declared order, one-based ordinals and the validated per-job migration
report. Keep workflow completion separate from observed preservation. Show
pending, failed and unsigned work explicitly and refuse ambiguous evidence
before emitting any report. Never run children, inspect media content, create
state or infer storage reclamation or deletion authority.

## Acceptance

Exercise mixed and completed queues, retries, invalid or changing records,
privacy, and zero-write behavior. Require independent review and installed
package verification. Pause after the release for a joint readiness review.

## Contract

A schema 1 report embeds schema 4 migration reports in manifest order. Missing
state is explicit. Existing state requires exact version, policy, independent
binding, private locks, strict lifecycle and all referenced artifacts. Recheck
recorded decisions against the accepted expectations, including final sign-off.
Reject duplicate JSON keys in private state and outcome readers to avoid
ambiguous records across reporting and execution.

Use the declaration checks shared with recovery and hold all existing locks
through projection and revalidation. Compare private entry snapshots and
repeat the outcome projection before output. Keep fresh media inspection in
execution and verification. Reporting inspects metadata and saved controls only.
A failed child remains reportable even if its permitted outcome is absent.

Exit 0 requires every sign-off. Exit 1 returns all rows with unfinished jobs,
including terminal unsigned jobs. Exit 2 refuses the whole report. Status 130
remains interruption. Storage totals count each job once, may include estimates
and cannot imply freed space. See the [public contract](../QUEUE_REPORT.md).
