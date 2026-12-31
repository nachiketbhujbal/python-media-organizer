# Collection analysis schema 1

Use one collection at a time. No preparation, queue or writable workspace
is required. These commands offer different costs and answer different questions.

```bash
pymo analyze "/path/to/collection" --inventory-only
pymo analyze "/path/to/collection" --json
pymo analyze "/path/to/collection" --full --json
```

The default hashes current bytes. Full mode also compares distinct versions
when a second version exists in the same media category. Install FFmpeg and
ffprobe for video comparisons. This is a duplicate estimate, not validation.
Use fresh validation and directional verification separately. No report is
permission to remove files. Count only one drive's working space at a time.
Retained review copies continue to occupy storage.

## Import contract

JSON is one object on standard output with no paths, filenames or media hashes.
The caller associates its own collection identifier at execution. Store
reports privately if needed. Do not associate saved reports by folder name,
file modification time or row number.

- `report_type` is `collection-analysis`, `schema_version` is 1.
  `tool_version` is the installed version. `analysis_id` is a new UUID per run.
  `started_at` and `completed_at` are UTC ISO 8601 timestamps.
  `elapsed_seconds` uses a monotonic clock.
- `mode` is `inventory`, `bytes` or `full`. `status` is `complete` (exit 0)
  or `partial` (exit 1). Fatal setup errors exit 2 without a report. An
  interrupt exits 130. Never promote missing or partial output to a complete
  estimate. Preserve previous results separately when refreshing.
- `inventory` includes files, logical bytes, subdirectories excluding the root,
  a `complete` flag, and `kinds` with files and bytes for each of `picture`,
  `video`, `audio`, `other` and `unknown`. These follow scan classification,
  including configured extensions and fallback when content is inconclusive.
  A complete inventory can coexist with partial content analysis.
- `scope` reports custom configuration presence, ignored entry points, excluded
  tool state entries and the files and bytes under the root review directory
  (`review_excluded_from_duplicates`). Regular review files are in inventory
  but never counted as savings. Ignored subtrees count once at their boundary.
  Link, special-file, read, traversal and stability problems appear in
  `issues` as sparse counters. Counters may overlap. Check all of them.
- `duplicates.byte_identical` is null in inventory mode. Otherwise it maps
  each of the five kinds to extra files and bytes. Within each kind, count
  all copies after one per SHA-256. No cross-collection matching occurs.
- `duplicates.content_only` is null unless full mode ran. It reports extra
  distinct versions by picture and video only, using the same displayed pixel
  and strict decoded playback algorithms as the exact finders. The largest,
  then oldest, then name-ordered keeper determines which bytes are extras.
  `duplicates.unassessed_versions` reports omitted versions by reason, including
  unavailable tools and unsupported or undecodable inputs. Partial totals are
  observations only. Missing evidence is never a measured zero.

For two copies each of two byte versions with identical displayed pixels,
there are two byte extras and one content-only extra. Keeping one of each
version preserves byte diversity. Dropping the other version could discard
metadata or encoding. Compare against the same measured scope and never
subtract totals across different runs to reconstruct either category.
