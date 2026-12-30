# ADR 0120 — Historical queue reports

- Status: Proposed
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
