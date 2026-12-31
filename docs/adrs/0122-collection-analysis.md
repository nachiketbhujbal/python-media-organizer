# ADR 0122: Read-only analysis before collection preparation

Status: Accepted

## Decision

Insert collection analysis in version 0.7.6. This supersedes the scheduling
slots in ADR 0108. Measurements move to 0.7.7, bounded intra-collection work
to 0.7.8 and cross-collection scheduling to 0.7.9. A collection can proceed
independently under ADR 0109 without a library-wide forecast.

Provide one opt-in aggregate report for an arbitrary collection layout.
Preserve existing scan and migration schemas. Inventory, byte analysis and
optional exact content analysis share one scope and file observations.
Count repeated bytes once per kind, then compare one representative of each
distinct picture or video version using existing exact algorithms and keeper
order. Audio, other and unknown kinds receive byte accounting only.
Do not infer a breakdown from unrelated reports. Unknown measurements remain
unavailable. Partial evidence cannot be complete.

## Consequences

Keep paths, filenames, content hashes and consumer-specific identifiers out of
the report. Consumers bind reports to their own records outside the package.
No cache, media, action history, tool state or report file is written by the
command. The result does not establish health, migration verification,
physical savings or authority to change a collection.
