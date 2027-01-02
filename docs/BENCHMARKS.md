# Exact video benchmarks

Run from the source checkout with the locked environment and local FFmpeg
and ffprobe on PATH. No collection argument is accepted. Omitting `--apply`
previews the suite. Each execution creates its own temporary synthetic
inputs and cleans up on normal exit. No production media moves run.

```sh
uv run --locked python -m benchmarks --suite smoke --apply
uv run --locked python -m benchmarks --suite packets --apply
uv run --locked python -m benchmarks --suite scaling --apply
uv run --locked python -m benchmarks --suite matrix --apply
```

Run one at a time on a quiet machine. The full suite needs a recent FFmpeg
build with the named encoders, lavfi, display rotation, tee, rawvideo,
framehash and framecrc. A missing capability fails the requested experiment.
Only short checks belong in CI. A successful command prints a single JSON
result to stdout. Progress on stderr is provisional. Discard interrupted
or failed trials and rerun in a fresh directory.

## What the suites measure

| Suite | Inputs and observations |
| --- | --- |
| smoke | FFV1 and PCM, a byte copy, a remux and different tone. Require one group, the same keeper and two identical planned moves. Compare one and two workers. Separately time three real duplicate previews with the normal cache enabled. Require two new fingerprints, two hits, then two hits and one new fingerprint. |
| packets | Repeat one known 8,294,400-byte RGBA packet 120 times per method, three rotated trials. Compare local reads, reads with hashlib, FFmpeg packet copy through a drained pipe and FFmpeg SHA-256 with stream copy. Check each hash against the known bytes. No compressed video decoding or conversion. |
| scaling | Reproduce four seconds of 1080p30 libx264 veryfast with silent stereo AAC at 48 kHz. Three sets of stage controls followed by three rounds with varied order. Each batch opens twelve independent descriptors on the same clip and forces twelve complete fingerprint computations at 1, 2, 3, 4, 6 or 8 workers. |
| matrix | One mixed batch per method at one and four workers. Rotated 720p variable-rate H.264 and delayed AAC tone, 4K HEVC without audio, 480p VP9, RGB FFV1, 1080p60 AV1, two minutes of 360p and ten minutes of 160×90 H.264. Requires libx264, libx265, libvpx-vp9 and libsvtav1. |

### Evidence

First generate the expected fingerprint using the retained FFmpeg framehash
path. Check the production default against it and retain a bounded reference
transcript. Streaming trials use the production encoder and frame assembler
with a per-record comparison. Compute a fresh SHA-256 per frame. Pair
observed timings with computed hashes in order and discard the CRC. Keep at most 1,024 unmatched records. Reference values
are used for comparison only. Recompute the audio through the existing
PCM path and independently assemble the versioned playback digest. A timing,
frame, audio or final digest difference fails the suite.

Only the benchmark transcript has a 20,000-frame fixture limit.
Production keeps bounded pending records and no transcript. The selector
drains pixels, packet timing and diagnostics. Incomplete or extra records,
malformed output, error diagnostics and nonzero exits fail. Tests also
exercise a longer clip, changed inputs, a damaged tail, cancellation, timeout
and child cleanup. Parallel batches remain developer experiments.
See [ADR 0135](adrs/0135-synthetic-video-benchmarks.md) and
[ADR 0137](adrs/0137-streaming-video-sha256.md).

### Reading a result

- Use median batch wall seconds per job across rounds. Divide the serial
  reference median by each median to compare throughput. Also report the
  range. A batch rate cannot predict latency for an individual video.
  Twelve jobs leave a short final wave at eight workers.
- The scaling controls include decode alone, decode and RGBA transport,
  each complete video signature, PCM audio and whole encoded file read
  with SHA-256. Controls overlap. Pipeline stages can run concurrently.
  The packet test also includes different process, pipe and file access
  costs. None of these measurements isolates a CPU instruction.
- CPU seconds sum parent and waited child user and system time. The two
  max RSS fields are cumulative process and child high-water observations
  in native getrusage units (bytes on macOS, KiB on Linux). They cannot
  be added to infer concurrent peak memory. Native thread counts, thermal
  behavior and shared storage contention require separate measurements.
- Fingerprint trials call primitives directly. Fixture generation, probing
  and reference preparation are outside the timed batches. The cache
  previews include startup, discovery and publication. Cold and warm refer
  to pymo records only. The operating system file cache stays in place.
  No stage measures end-to-end migration time.
