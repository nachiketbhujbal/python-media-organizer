# ADR 0126: Separate still-image validation from duplicate eligibility

Status: Accepted

## Context

An extension can be known to the classifier, absent from the local decoder
registry, protected from correction and excluded from duplicate discovery.
These decisions serve different purposes. The absence of a decoder for a
filename suffix cannot establish the actual encoding of the file.

## Decision

For a picture named with a HEIC or HEIF suffix, try Pillow on the stable
descriptor. Report a decoded JPEG as an extension mismatch. Keep the
existing standard verification and full frame loading. An unidentified
input with a recognized HEIF major brand in a complete initial file-type
box and no registered HEIC or HEIF decoder gets an unsupported warning.
This recognizes a container, never its health. Do not turn a damaged
JPEG, a truncated type box or a registered decoder failure into that warning.
Meaningful non-media signatures still bypass image decoding.

Keep automatic correction protected for HEIC and HEIF. Add the already
accepted JPEG aliases JPE and JFIF to packaged duplicate eligibility.
The finder, cache warm and refresh, policy planner and migration pixel
comparison share the configured extensions. Neither the pixel algorithm
nor the keeper rule changes. Exact displayed pixels cannot establish byte
identity. Protected HEIF names stay outside the default finder even when
validation identifies a JPEG.

Report the non-ignored regular files directly in `pics` in two partitions.
Eligible plus excluded equals that inventory. Compared plus skipped equals
eligible. Count a cached successful inspection as compared. Report counts
even on an empty selection. Keep paths private in summary mode. Preserve
the existing typed outcome and migration report schemas.

## Consequences

Advance standard and full validation algorithms to v3. Recognize v1 and v2
as historical, stale evidence. Bind picture validation reuse to the local
Pillow version and HEIC/HEIF registrations. Keep cached health opt-in.
No HEIF codec is bundled or fetched. The wider JPEG selection can identify
additional duplicate groups. Review a fresh preview before applying.
