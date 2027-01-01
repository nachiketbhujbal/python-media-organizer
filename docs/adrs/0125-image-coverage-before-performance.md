# ADR 0125: Complete image coverage before performance work

Status: Accepted

## Decision

Finish the 0.7 line by addressing image coverage. A successful byte inventory
can coexist with an incomplete decoded comparison. Explain that distinction
before optimizing the work. Start with HEIC, HEIF and JPEG variants in
0.7.7, then address GIF validation and animated comparison in 0.7.8.
Keep protected extensions unchanged until a separate policy review.

This supersedes only the future scheduling slots of
[ADR 0122](0122-collection-analysis.md). Move measurement to 0.8.0, bounded
work within one collection to 0.8.2 and conditional work across collections
to 0.8.6. Keep the acceptance criteria in
[ADR 0124](0124-exact-video-performance-direction.md). Test optimized
hashing with one worker in 0.8.1 before combining it with parallelism.
Review performance, correctness and readiness after 0.8.2.

## Consequences

The [release map](../ROADMAP.md#release-map) groups native transfer in 0.9,
targeted maintenance in 0.10 and disposition and recovery in 0.11.
Version 1.0 is a stability target. Later implementation details may change.
Lossless compression remains optional research. Reading an existing archive
and creating a new one have independent acceptance criteria.

This plan authorizes no release, media change or new mutation policy. Each
implementation needs its own evidence and review. Keep the original bytes
available and report unsupported cases explicitly.
