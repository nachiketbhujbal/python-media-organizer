# ADR 0128 — Validate and compare complete GIF playback

- Status: Accepted
- Date: 2027-01-01
- Applies: ADRs 0125 and 0126

## Context

A matching first frame says nothing about the rest of a sequence. A decoder
can also finish producing pixels before it reaches the end of the file.
The image finder, planner, analysis and fresh migration comparison need the
same evidence. Health checks and extension correction need a complete read
even when the caller requests no fingerprint.

## Decision

Use the stable descriptor for a GIF signature check, a sequential structural
pass and a sequential Pillow decode. Require valid canvas and frame bounds,
palette references, graphic controls, image data sub-blocks, a closed LZW
stream with exactly the stated pixel count, and a final trailer. A bounded
dictionary checks expansion lengths. Pillow renders each frame. Neither pass
stores the complete animation. Apply the same checks under standard and full
validation. Count multiple frames as a characteristic.

A supported animation fingerprint binds the canvas, number and order of
frames, each composited RGBA canvas, frame rectangles, raw graphic controls
(including delay, disposal and transparency), background, aspect and loop
declaration. Distinguish an absent loop from unlimited repetition. Exclude
comments. Untimed single frames without a loop share the existing still RGBA
comparison. Conservative representation differences may prevent a match.
The contract concerns these exact observations under one decoder runtime,
without promising identical playback on every player or byte preservation.

Interactive input, text rendering and unknown applications receive no
playback claim or extension correction. Report a warning for unsupported
controls and an error for malformed structure or failed decoding. Other
multi-frame formats remain excluded from exact comparison. Preserve normal
preview, logged apply, undo, cache and fresh verification boundaries.
Supported GIF content under an eligible misleading name can be corrected
to `.gif`. The collection renamer retains the suffix and never transcodes.

## Consequences

Use displayed-pixel algorithm v2 and validation algorithms v4. Older
evidence stays readable and stale. A new scan can find additional duplicates.
Keep the byte layer independent and review a new preview before applying.
The former blanket animation exclusion in MIG-010 remains applicable to
sequences outside this supported subset.

Extend the schedule in ADR 0125 with a 0.7.9 decision on JPEG and GIF
content behind HEIC or HEIF names before performance work. Require fresh
signature and full decoder agreement, no ambiguous or unsupported inputs,
and reversible collision-safe changes. This release preserves both
protected suffixes. No native HEIF decoding or format conversion is implied.
