# ADR 0124: Optimize exact video hashing and bound parallel work

Status: Accepted for investigation and implementation planning

## Context

[Synthetic measurements](../RESEARCH.md#exact-video-fingerprinting-experiment)
show that both the location of per-frame SHA-256 computation and the number
of independent decodes can affect throughput. A short, repeated input cannot
establish a safe worker count or performance on other collections.

## Decision

Pursue optimized per-frame SHA-256 and configurable parallel fingerprinting
together. Test each independently against the existing one-worker reference.
Keep the reference available for comparison and retain a sequential path.
Worker selection must be bounded. Choose an automatic limit only after
measuring sustained loads, including FFmpeg's own threads and shared storage.

Keep [ADR 0122](0122-collection-analysis.md)'s order of measurement, work
within a collection, then conditional scheduling across collections. A faster
fingerprint implementation does not authorize another collection to start.

## Acceptance

- Reproduce the canonical frame hashes, presentation times, durations, sizes,
  orientation, audio and relative start times. Preserve exact group membership,
  keeper choice, skip reasons and deterministic move plans.
- Preserve descriptor-pinned reads, local-only decoding, bounded streaming,
  timeouts, cancellation and failure handling. Publish only validated cache
  evidence through the coordinated writer. Keep journaled mutations ordered.
- Check cold and warm runs, interruption and recovery, and previously valid
  cache records. If compatibility cannot be demonstrated, isolate the evidence
  under a new algorithm identity before any reuse.
- Require representative performance and correctness evidence before enabling
  parallelism. Keep fresh migration checks independent of cached results.

## Scope

The choice of transport, worker defaults and command syntax remains open.
The [planning map](../ROADMAP.md#release-map) proposes later milestones.
This decision changes no command, release, cache format or migration authority.
