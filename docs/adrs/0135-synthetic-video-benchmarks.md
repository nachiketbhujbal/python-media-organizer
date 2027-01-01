# ADR 0135 — Measure exact video fingerprints on generated inputs

- Status: Accepted
- Date: 2027-01-01
- Applies: ADR 0124

## Decision

Ship a [developer benchmark](../BENCHMARKS.md) in the source distribution.
Give it no collection argument, installed command or path into production
analysis. Generate all data in fresh temporary storage on explicit request.
The current playback implementation remains the reference.

Compare the reference and a streaming SHA-256 prototype at multiple worker
counts. Require ordered equality of every presentation time, duration, frame
size and SHA-256, decoded audio digest and length, frame count and complete
playback fingerprint. Reject incomplete runs. Use the existing planner and
check actual default cache behavior separately. Keep mutation out of scope.

## Consequences

The experiment may keep up to 20,000 reference records per generated clip.
A production implementation must work independently of those records.
A successful trial provides evidence for its fixtures only. Worker policy,
production failure parity, compatibility of persisted evidence and any
changes to migration or cache handling remain separate decisions. CI checks
correctness on small fixtures without a timing threshold. Larger measurement
runs are explicit and machine-specific.
