# ADR 0137 — Stream exact video SHA-256 with one worker

- Status: Accepted
- Date: 2027-01-02
- Applies: ADRs 0124 and 0135

## Decision

Use one FFmpeg rawvideo encoder with the existing local descriptor,
normalization filters, display rotation, passthrough timing and filter time
base. Tee each packet to independent RGBA and framecrc pipes. Keep stderr
separate. Stream the bytes into hashlib SHA-256, resetting at each frame.
Pair timing and digest in order and check the declared dimensions, microsecond
time base, record shape, packet length and complete consumption on both pipes.
Discard the CRC. The canonical line remains
`pts,duration,size,sha256` plus LF. Preserve the exact PCM normalization,
relative start offsets, probe structure and `exact-playback-v2` digest.
No production worker pool or new configuration is introduced.

Bound line length to 4,096 bytes and unmatched records to 1,024 on either
pipe. These are internal transport limits. No full decoded frame, video or
reference transcript is retained. The benchmark comparison alone stores up
to 20,000 reference rows. Production has no such frame-count ceiling.

Keep the original FFmpeg SHA-256 framehash backend for comparison and for
recognized missing output formats before any payload or timing output.
Share the remaining video deadline across this fallback. Fail closed on
other failures, unexpected output, timeouts and partial frames. Drain
diagnostics alongside the two streams, keep heartbeat callbacks active,
and close descriptors and reap the child on cancellation or error.

## Cache compatibility

A generated truncated input produced only a prefix and an error diagnostic
with process status zero. Older playback cache records cannot distinguish
that result from a clean completion. Both fresh paths now reject error-level
diagnostics from either video or audio even with a zero exit. This does
not prove that FFmpeg can detect all damage.

Keep the playback digest identity separate from the cache acceptance key.
Use `exact-playback-v2-strict-decode-v1` for newly accepted evidence.
Older rows remain readable and are counted as stale. Recompute only needed
video fingerprints, then reuse them under the same content and runtime
checks. Preserve the schema and all unrelated cache namespaces. Never use
cached results for fresh migration verification.

## Evidence required

Compare complete ordered records and decisions against the independent
reference. Exercise long inputs, a partially decodable tail, changing files,
overly skewed pipes, interruption, timeout and real cache upgrade. Use
generated fixtures only. Record measurements separately from correctness
gates. See [the benchmark guide](../BENCHMARKS.md).
