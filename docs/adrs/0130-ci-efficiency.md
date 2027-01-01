# ADR 0130 — Keep CI bounded and exercise real storage boundaries

- Status: Accepted
- Date: 2027-01-01
- Supersedes the scheduling of protected suffix correction in ADR 0128

## Decision

Use 0.7.9 for hosted CI reliability. Review protected JPEG and GIF name
correction in 0.7.10, ahead of the 0.8 performance series. Keep the
classification, platform coverage, unconditional gate and tag workflow of
ADR 0081. No change to runtime behavior or runner ownership.

Give each full platform job twenty minutes. A slow package mirror or
variable subprocess startup can consume the old ten-minute budget. Keep
shorter budgets for classification, documentation, release and aggregation.
Reuse available native tools after checking them. Limit optional packages
on Linux. Cache only Homebrew downloads on macOS, scoped by platform,
architecture, OS version and week. Homebrew still handles installation.
Retain the locked uv cache and immutable action references.

Run both real cross-filesystem tests once per full job. Use a temporary
APFS disk image on macOS and shared memory on Linux. Check device IDs and
isolate each test in its own temporary directory. Refuse missing, skipped,
failed or repeated required cases. Detach the image on shell exit.
Locally an unavailable default device may skip the tests. Explicitly
configured test storage must work.

## Tradeoffs

Show slow tests and aggregate module durations including setup and teardown.
Keep time out of assertions. Share a signed-off synthetic history only
across reversible report probes. Restore its original outcome and verify
acceptance after each probe. Reuse an unsigned history for two consecutive
refusals, checking zero writes separately. Keep distinct process and
filesystem histories for actual transitions.

Retain all three coverage, hook and build jobs. Native dependencies,
filesystem semantics and packaging environments differ. The inexpensive
repeated checks are a smaller opportunity than repeated child startup.
Reassess using measured runs before considering parallelism or moving
checks between platforms. See the [measurements](../RESEARCH.md#ci-timing).
