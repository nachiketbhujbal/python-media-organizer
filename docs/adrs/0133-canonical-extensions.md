# ADR 0133 — Canonical extensions and verified protected-name corrections

- Status: Accepted
- Date: 2027-01-01
- Supersedes the valid-synonym default in ADR 0082 and the blanket HEIC/HEIF
  name protection in ADRs 0126 and 0128

## Decision

Keep suffix decisions in `correct-extensions`. A false or missing suffix is
a correction. A valid alternative or capitalization change is normalization.
Use the first, lowercase spelling from the existing packaged mapping for
each supported image or unambiguous video family. No re-encoding occurs.
Default to both operations. The standalone `--preserve-valid-extensions`
flag and the boolean `extension_correction.preserve_valid_extensions`
setting suppress only normalization. The latter also applies to policy
planning and migration through the existing configuration mechanism.
Neither setting can change a format mapping or the evidence required.

Keep HEIC and HEIF in the protected set. For these two suffixes only,
allow a JPEG marker prefix or GIF87a/GIF89a signature and a fresh matching
full decode on the same stable descriptor to establish a correction.
Reject conflicting type evidence. GIF structure, all frames and supported
playback must pass. Genuine containers, other signatures and incomplete
decodes give no rename authority. No new codec or cache evidence is used.

## Safety and reporting

Retain preview and explicit apply, descriptor-relative atomic no-replace
renames, the existing action journal, rehashing and exact undo. A spelling
change can resolve to the original entry on a case-insensitive filesystem.
Require the same regular file and exactly the expected directory entry,
checking spelling again after movement and during recovery. A second real
name, including a hard link, remains occupied. Reserve planned targets in
deterministic order. Never enter ignored scope or use a temporary media
rename. A filesystem refusing the primitive stops execution safely.

Show separate human counts. Keep transformation outcomes and migration
reports as aggregate counts of files changed by the stage. Existing
decision digests bind the actual source, target, type and byte hash.
Virtual policy planning permits the same suffix-only spelling transition
within an otherwise unambiguous namespace. Undo uses the recorded names.

## Consequences

A corrected file can become eligible for downstream comparison. Neither
duplicate selection rules nor the general renamer change. Review fresh
previews on upgrade. Earlier runs and their evidence are historical.
No automatic repair of completed collections is performed.
