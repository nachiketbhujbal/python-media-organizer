# Research notebook

This document records product research, source-audit results, design evidence,
privacy standards, licensing cautions, and open questions. Work with an
accepted delivery target is promoted into [ROADMAP.md](ROADMAP.md); shipped
behavior is recorded in [CHANGELOG.md](CHANGELOG.md).

Original research snapshot: **2026-08-29**. Later experiments are dated
individually.

## Current decision

Continue building the project as a custom, local-first Python package named
**python-media-organizer**, versioned from signed-off Git tags. Its command-line
name is **`pymo`**.

Existing behavior has several unusual safety properties that none of the
researched products combines:

- dry-run-first operation with an explicit `--apply` boundary;
- no automatic media deletion and no overwriting;
- duplicate isolation into review folders instead of deletion;
- collision-safe moves and renames;
- post-operation verification;
- an append-only, per-collection action history;
- dependency-aware undo across separate tools;
- deterministic duplicate definitions instead of opaque similarity decisions;
- simple, auditable dependencies and no cloud services or telemetry.

The implemented configuration foundation uses immutable packaged TOML defaults
plus an optional collection-root `.pymo.toml` or explicit `--config` extension.
It is deliberately constrained data, not executable rules. Shared ignore
patterns apply to organization, renaming, and both duplicate finders so common
operating-system metadata and tool state remain untouched.

Local AI remains acceptable in principle, including models downloaded to the
machine, but it is a future, explicitly optional feature. Its likely first use
would be descriptive file-naming assistance. It is not a current priority and
must never require hosted inference or upload media.

## Research method and limits

The audit used official project pages, source repositories, package metadata,
and a disposable Python virtual environment. No third-party tool was run
against any real collection.

For Home Media Organizer, release `0.3.7` was downloaded and extracted, its
source repository was cloned, destructive operations and network-related code
were searched, and a dependency-resolution dry run was completed. The full
dependency set was not installed because the resolution itself demonstrated a
very large and unnecessary runtime surface.

For PyPipeline, the advertised website, pricing and FAQ text, HTML resources,
PyPI endpoint, and GitHub endpoint were inspected. Its CLI could not be
installed or source-audited because the advertised package and repository did
not exist publicly at the time of research.

Static source review can find explicit uploads, telemetry SDKs, network
clients, and automatic download paths, but it cannot prove that every binary
dependency is harmless. Strong privacy therefore requires both source design
and enforceable runtime constraints.

## Product audit: Home Media Organizer

Sources:

- <https://pypi.org/project/home-media-organizer/>
- <https://github.com/BoPeng/home-media-organizer>
- <https://home-media-organizer.readthedocs.io/>

Audited release: `0.3.7`, published 2025-03-02. PyPI labels it pre-alpha and
the package is MIT licensed.

### Useful capabilities

- Organizes photos and videos using EXIF-derived dates.
- Supports configurable date-based directory and filename patterns.
- Reads, writes, shifts, and searches EXIF information through ExifTool.
- Detects exact byte-content duplicates independently of filenames.
- Compares two collections by content, which can reveal missing, changed,
  renamed, or reorganized copies.
- Maintains a SQLite metadata/tag manifest.
- Validates some media formats.
- Provides tag queries and local AI classification for faces, age, gender,
  emotion, and NSFW categories.

### Safety problems

The tool is not compatible with this project's non-destructive standard.

- Duplicate handling calls `os.remove()` and permanently deletes copies.
- Batch duplicate handling keeps the longest/deepest pathname, which is not a
  reliable proxy for originality or quality.
- Interactive duplicate selection also permanently removes unselected files.
- Rename and organization code can delete the source when it finds an exact
  copy at the canonical destination.
- Cleanup directly unlinks configured files.
- Validation can remove corrupt or changed files.
- There is no append-only action journal or general undo system.
- The SQLite manifest stores file metadata and tags; it is not a reversible
  transaction log.
- Prompt handling defaults to `y`, while this project requires explicit apply.
- Dry run is an option rather than the central operational contract.

Its duplicate definition is whole-file content identity. It does not match
images by displayed pixels while ignoring metadata, and it does not provide
decoded-content video matching.

### Privacy and dependency findings

No obvious first-party telemetry, analytics SDK, or intentional media-upload
path was found in the `0.3.7` package source. This is a limited positive result,
not a complete guarantee about all dependencies.

AI models may download additional files. The mandatory dependency graph also
contains network-capable libraries such as Requests and gdown. A simulated
installation resolved **75 packages**, including:

- DeepFace;
- TensorFlow, with a roughly 239.5 MiB platform wheel in the audit;
- Keras and tf-keras;
- NudeNet;
- ONNX Runtime;
- OpenCV and OpenCV-headless;
- Flask, Flask-CORS, and Gunicorn;
- Requests and gdown;
- NumPy, pandas, Pillow, and several model-support packages.

These AI dependencies are mandatory rather than separated into optional
extras. That greatly increases installation size, audit surface, binary supply
chain, and the chance of unexpected network behavior for users who only want
file organization.

The current source also initializes its cache and manifest under
`~/.ai-marketplace-monitor` instead of the documented Home Media Organizer
directory. This appears to be a copy-and-paste path bug, not proof of
telemetry, but it is a meaningful quality-control warning.

The cloned source had only 14 discovered test functions at the audit snapshot.

### Conclusion

Do not use Home Media Organizer on the real collections. Reuse concepts such
as metadata inspection, date-resolution policy, validation, and
collection-to-collection comparison under this project's stronger safety
model. MIT-licensed source can be consulted or reused only with appropriate
license and attribution handling.

## Product audit: PyPipeline

Sources advertised by the product:

- <https://pypipeline.com/#pricing>
- <https://pypi.org/project/pypipeline-cli/>
- <https://github.com/PyPipeline/pypipeline>

### Advertised capabilities

- A free MIT command-line tool.
- Fast SQLite media indexing.
- Exact duplicate detection by content hash.
- Organization preview and safe file operations.
- Local semantic search through Ollama.
- A terminal user interface.
- A paid desktop application.
- Cloud index synchronization, hosted AI, visual duplicate detection, and a
  web dashboard in future paid offerings.

### Verifiability and privacy findings

As of the research date, both the advertised PyPI package and GitHub repository
returned HTTP 404. `pip` reported no available `pypipeline-cli` distribution.
The paid offerings were still presented through a waitlist. Consequently, no
CLI package, dependency graph, source code, tests, telemetry behavior, or file
mutation implementation could be verified.

The marketing site says the free tool is local and private, but also says that
Pro synchronizes filenames and metadata and that paid features include hosted
AI. Even without uploading the media bytes, transmitting filenames and
metadata violates the strict requirement that collection information remain
local. Cloud and hosted AI are therefore disqualified.

The downloaded landing-page HTML contained no obvious analytics package. It
loads a GitHub star badge, and submitting the waitlist form sends the supplied
email address to a Cloudflare Worker. This says nothing about the unavailable
CLI.

### Conclusion

Do not adopt PyPipeline unless a real public release and source repository
appear and can be audited independently. Its local SQLite index and search UX
are useful concepts, but its current claims are not verifiable.

## Other local and open-source alternatives

### Czkawka

Source: <https://github.com/qarmin/czkawka>

Czkawka is the strongest general-purpose reference found. It is implemented in
Rust, has GUI and CLI frontends, exposes a reusable core, and states that it has
no Internet access and collects no user information or statistics.

Useful ideas:

- BLAKE3/full-content duplicate detection with size and pre-hash filtering.
- Persistent hash and thumbnail caches for fast rescans.
- Similar-image hashing with selectable algorithms and geometric invariance.
- Similar-video scanning using FFmpeg.
- JSON output for automation.
- Reference/protected directories.
- Bad-extension, corrupt-file, empty-folder, and unwanted-name scanners.
- EXIF removal and video optimization as separate tools.

Limitations for this project:

- It can delete, trash, or hard-link files.
- It does not participate in a shared cross-tool undo history.
- Its similar-media thresholds are not the same as this project's exact
  duplicate definitions.

If used independently, use reporting only or mount the source library
read-only. Czkawka's MIT components are the most practical source-reference
candidate when licensing and attribution are preserved.

### Video Duplicate Finder

Sources:

- <https://github.com/0x90d/videoduplicatefinder>
- <https://github.com/0x90d/videoduplicatefinder/wiki/How-Duplicate-Detection-Works/09c2e2a3fdbeda3ebfe5d8fe4a1ead5054aab9ad>

This is the strongest specialized video-matching reference.

Useful ideas:

- Sample frames across a video's duration.
- Use perceptual hashes to find re-encodes, resized versions, watermarks, and
  mirrored copies.
- Cache scan fingerprints for very fast rescans.
- Find shorter clips inside longer videos using Chromaprint-style audio
  fingerprints and sliding-window comparison.
- Confirm an audio partial-match using decoded video frames to reduce false
  positives from shared soundtracks.
- Rank likely keepers using resolution, bitrate, duration, and quality.
- Provide both exact/conservative and fuzzy/aggressive scan profiles.
- Offer CLI, GUI, and local web interfaces backed by one engine.
- Recommend dry run and provide trash as a safer alternative to deletion.

Its optional AI pass uses DINOv2 visual embeddings through ONNX Runtime. The
project says inference is local and nothing is uploaded. Enabling it downloads
about 100 MiB of runtime/model components once and verifies the model hash.

Limitations:

- Its main purpose is similarity, not strict decoded equivalence.
- It supports permanent deletion.
- It has no shared append-only action history.
- It is AGPLv3. Concepts and published algorithms can be studied, but source
  must not be copied into a differently licensed package without a deliberate
  licensing decision.

The audio-offset plus visual-confirmation design is especially valuable for a
future report-only partial-clip finder.

### digiKam

Sources:

- <https://www.digikam.org/about/>
- <https://docs.digikam.org/en/maintenance_tools/maintenance_duplicates.html>
- <https://docs.digikam.org/en/maintenance_tools/maintenance_quality.html>
- <https://docs.digikam.org/en/setup_application/metadata_settings.html>

digiKam is the strongest complete graphical library manager in the research.
It states that photos, metadata, settings, and AI processing remain local.

Useful ideas:

- A local searchable catalog without forcing physical reorganization.
- EXIF, IPTC, and XMP reading and writing.
- Sidecar metadata and configurable metadata synchronization.
- Duplicate and similarity fingerprints.
- Face recognition, auto-tags, natural-language search, and local models.
- Image-quality scoring using either local deep learning or deterministic
  factors: blur, noise, exposure, and compression.
- Explicit user labels for accepted, pending, and rejected items.
- Rebuildable fingerprints, thumbnails, and database maintenance stages.

Limitations:

- It is a large GUI application and database ecosystem rather than a focused
  reversible CLI.
- It can write embedded metadata and provides cloud export integrations.
- Its database/actions do not integrate with this project's action log.

digiKam may be useful as an optional companion application configured not to
write original media, but it is not a replacement for `pymo`.

### organize

Source: <https://github.com/tfeldmann/organize>

Useful ideas:

- Reusable YAML rules and named profiles.
- EXIF filters and filename/path templates.
- Conflict-resolution policies.
- A dedicated simulation command.
- Machine-readable JSONL output.
- Config validation and debugging.

Limitations:

- Rules may invoke arbitrary Python and shell commands.
- Deletion is a normal action.
- There is no shared reversible transaction history.

The configuration and explainable simulation UX are worth adapting later, but
`pymo` should expose a constrained schema rather than arbitrary code execution.

### Phockup

Source: <https://github.com/ivandokov/phockup>

Useful ideas:

- Copy-first ingestion by default.
- EXIF date-field priority configuration.
- Filename-regex and filesystem-time fallbacks.
- An `unknown` destination for media with no trustworthy date.
- Checksum comparison before resolving target collisions.
- Date-range filters and traversal-depth controls.
- Device/user suffixes for merging multiple sources.

Limitations:

- Its year/month/day layout is different from this project's collection model.
- It has no durable undo or cross-tool dependency tracking.

### dupeGuru

Sources:

- <https://github.com/arsenetar/dupeguru>
- <https://github.com/arsenetar/dupeguru/blob/master/help/en/scan.rst>

Useful ideas:

- Protected reference folders.
- Fuzzy filename and music-tag comparison.
- A picture mode that divides decoded images into blocks and compares average
  colors.
- EXIF-timestamp comparison as an optional signal.
- Cached picture analysis and multi-core comparisons.

Limitations:

- EXIF timestamp equality alone has serious false-positive risk.
- The image comparison can become quadratic.
- It is GPLv3 and should be treated as a conceptual reference unless the
  project's license is deliberately made compatible.
- It lacks `pymo`'s action-log and review-folder model.

## Durable privacy and security standard

The core package should make privacy an architectural guarantee rather than a
marketing setting.

### Core rules

- No telemetry, analytics, crash reporting, accounts, or cloud synchronization.
- No HTTP client or hosted-AI dependency in the normal dependency graph.
- No automatic downloads during ordinary commands.
- No filenames, hashes, metadata, thumbnails, embeddings, or statistics leave
  the machine.
- All file and cache paths stay within explicitly documented local locations.
- Never follow symbolic links into unapproved locations.
- Never accept a URL where a local media path is expected.
- Restrict FFmpeg inputs to local files and disable unnecessary network
  protocols where practical.
- Keep dependencies minimal, pinned within sensible compatibility ranges, and
  separated into optional extras.
- Record an SBOM/dependency inventory for releases and run dependency audits.
- Test the core with outbound socket creation blocked.

### Future local AI rules

- AI is an optional extra, never a core dependency.
- No hosted fallback exists.
- Model origin, license, size, checksum, and version are documented.
- Model installation is an explicit command or manual step.
- Downloads require an explicit user action and SHA-256 verification.
- Inference runs locally with networking denied.
- Results are suggestions stored in a local index or sidecar until explicitly
  applied.
- AI-generated names or tags expose confidence and never overwrite originals.
- Person identification and sensitive demographic classification require a
  separate ethical/privacy decision and are not part of the naming roadmap.

## Licensing guidance

**Decision promoted:** version 0.5.8 adopts Apache-2.0 and completes the
controlled public transition. ADR 0081 owns the license, workflow, branch/tag
protection, issue, and security-reporting decision. The audited repository was
made public early to restore standard-runner verification; server-enforced
branch/tag protections and conservative Actions controls were installed before
workflow execution, while versioned license, issue, and security files land in
0.5.8.

Apache-2.0 is permissive while making the copyright grant, patent grant and
termination, notice retention, and lack of a trademark grant explicit. It does
not grant a fork authority over this repository, its `main` branch, releases,
or project identity. Accepted contributions will use the same license; no
history rewrite or contributor license agreement is planned for the current
sole-maintainer boundary.

- Home Media Organizer, Czkawka core/CLI, organize, and Phockup provide
  MIT-licensed source or components. Preserve copyright and license notices
  when code—not merely an idea—is reused.
- dupeGuru is GPLv3.
- Video Duplicate Finder is AGPLv3.
- GPL/AGPL source should not be copied into this package without a deliberate
  compatible licensing decision. Learn from algorithms, documentation, tests,
  and user experience, then implement independently from suitable primary
  references.
- Model licenses and datasets must be reviewed separately from inference
  runtime licenses before any AI feature ships.

## Media truthfulness, damage, and remediation

**Status: research only, with three shipped exceptions.** The
classification-severity correction described below shipped in 0.5.5,
confidence-gated container and extension detection shipped in 0.5.6, and the
separate reversible correction command shipped in 0.5.9 under ADR 0082. Validation
remediation guidance, damaged-media isolation folders, byte-changing repair,
container conversion, and damaged-media quarantine are all recorded here for
later evaluation and must not be implemented on the strength of this record
alone. Several questions below are deliberately unresolved.

### What prompted it

Two observations from local acceptance work, stated generically.

First, validation detects a still image whose decoded format disagrees with its filename extension
and reports `extension_content_mismatch`, but the equivalent video check is only category-level:
classification asks whether the detected content and the extension are both video, so an MPEG
transport stream named `.mp4`, a Matroska named `.mp4`, or a QuickTime file named `.webm` are all
accepted in silence. A real file of the first kind decoded without a single error and played
correctly in any player supporting its true container. Nothing about it was damaged. The report was
simply silent about the one thing that was untrue: its name.

Second, two still images failed full decode with the same finding code and the same exit status
despite being nothing alike. Both were truncated. One lost only its end-of-image terminator, so
every row of pixel data decodes and the picture is visually complete. The other lost the terminator
*and* a substantial share of its trailing scan data, so it renders a large flat region where image
content used to be. The same two-byte repair would make either file conform to the format; only in
the first case does that produce a file with nothing missing.

### Two independent axes

Damage resisted a single classification because two separate questions are being asked:

| | Content complete | Content provably incomplete |
| --- | --- | --- |
| **Structurally valid** | healthy | valid but permanently lossy |
| **Structurally invalid** | repairable to fully healthy | repairable only to valid-but-lossy |

Structural validity is about conformance to the format specification, and is often repairable.
Content completeness is about whether data is provably gone, and is never repairable. A file can be
in any of the four states, and remediation only ever moves a file leftward along the structural
axis; it can never move it upward.

Any future taxonomy, folder, report, or command must keep these axes separate. Conflating them is
what makes "corrupt" an unhelpful word.

### Terminology

- **Conversion** is the umbrella term for producing a new file in a different format. Both kinds
  below are conversions.
- **Remux** repackages: the encoded bitstreams are copied unchanged into a different container.
  Decoded output is bit-for-bit identical, so a remuxed file can be *proven* equivalent under the
  existing strict decoded-playback definition.
- **Transcode** re-encodes: streams are decoded and recompressed. Decoded output is not identical
  and quality is lost. A transcode can never satisfy the strict playback definition, so discarding
  a transcode's original is genuine, unrecoverable loss.
- **Repair** is distinct from conversion. A repair corrects a file that violates its own format so
  that conforming decoders accept it. The container and encoding are unchanged.

The distinction is load-bearing rather than pedantic. Correcting a false extension changes no
bytes. A repair changes bytes to fix a defect in the file. A remux changes bytes while provably
preserving essence. A transcode changes bytes and provably loses some. Those four operations carry
four different risks and must never be offered through one undifferentiated interface.

### Validation remediation and guidance

Validation should eventually answer “what can I safely do next?” without
silently repairing, ignoring, or deleting evidence. The remediation design
should classify findings by actionability:

- an extension/content mismatch can support a separately reviewed, reversible
  extension-normalization plan when decoder and signature evidence agree;
- a decode failure may support reversible quarantine into a dedicated review
  tree, but cannot be described as repaired and must remain represented in
  subsequent baseline comparison;
- an unsupported recognized format is unverified, not corrupt; resolving it
  requires an explicit, locally installed decoder with reviewed provenance or
  continued exact-byte preservation; and
- informational stream findings need an explanation and usually no mutation.

Remediation must remain dry-run-first, action-journaled, collision-safe, and
separate from ordinary validation. It must define ordering with organization
and renaming, retain the original finding and evidence, and recommend fresh
validation plus migration verification afterward. Quarantine must never become
an implicit ignore list.

### Container and extension truthfulness

Version 0.5.6 uses the ffprobe result standard validation already obtains for every non-empty video,
so container-family comparison adds no probe invocation. The check compares a confidently reported
demuxer family against the family implied by the extension and reports a distinct
`container_extension_mismatch` code at warning severity.
The code is deliberately separate from `extension_content_mismatch`: overloading one code with a
fourth meaning would leave the aggregate report unable to distinguish a misnamed container from
content that is not video at all, with only prose as the discriminator.

The comparison must be **family-level**, never exact-string, because several extensions
legitimately share one demuxer:

| Extension | Expected `format_name` family |
| --- | --- |
| `.3g2`, `.3gp`, `.m4v`, `.mov`, `.mp4` | `mov,mp4,m4a,3gp,3g2,mj2` |
| `.mkv`, `.webm` | `matroska,webm` |
| `.ts`, `.m2ts`, `.mts` | `mpegts` |
| `.avi`, `.divx` | `avi` |
| `.asf`, `.wmv` | `asf` or `asf_o` |
| `.flv` | `flv` |
| `.mpe`, `.mpeg`, `.mpg` | `mpeg` or `mpegvideo` |
| `.vob` | `mpeg` |
| `.rm`, `.rmvb` | `rm` |
| `.ogv` | `ogg` |

ADR 0079 records the resulting limits rather than leaving them implicit:

- MP4 versus MOV, and Matroska versus WebM, are **not distinguishable** by this method, and that is
  acceptable — both pairs are genuinely one container family, and a name inside its own family is
  not a lie worth reporting.
- `.ts` versus `.m2ts`/`.mts` are also reported identically as `mpegts`, although BDAV streams use
  192-byte packets with a timestamp prefix while plain transport streams use 188-byte packets.
  Distinguishing them requires packet-level inspection and is out of scope; the detector must not
  claim a precision it does not have.
- A mismatch is a **warning**, never an error. A misdescribed container is not damage, the media is
  not harmed, and exit status must not change.

Local FFmpeg/ffprobe 9.0.1 measurements initially made a maximum-score boundary look sufficient:
generated MP4, MPEG-TS, Matroska, AVI, ASF, and FLV fixtures reported their listed families with
probe score 100; a raw MPEG-2 elementary stream reported `mpegvideo` at 51, and a generated MPEG
program stream reported `mpeg` at 26. The first three-platform run disproved that boundary. The
FFmpeg builds on macOS, Ubuntu, and Fedora reported the same short valid MPEG-TS fixture as `mpegts`
with score 50, while local FFmpeg 9 reported 100.

FFmpeg's own MPEG-TS probe can return half of `AVPROBE_SCORE_MAX` for a valid short transport stream,
and its public probing contract recommends retry only at scores at or below one quarter of the
maximum. Pymo probes an extensionless descriptor path, so the separately defined filename-extension
score of 50 cannot contribute. The implemented boundary is therefore an integer content score from
50 through 100. Generic `.mpe`, `.mpeg`, and `.mpg` policy accepts both `mpeg` program streams and
`mpegvideo` elementary streams; a raw elementary stream under an unrelated extension remains a
truthful mismatch. Missing, malformed, below-50, above-maximum, or unmapped evidence makes no claim.
The durable primary references are FFmpeg's
[MPEG-TS probe implementation](https://www.ffmpeg.org/doxygen/8.0/mpegts_8c_source.html#l03057),
[probe-score constants](https://ffmpeg.org/doxygen/8.0/avformat_8h.html#l00458), and
[input-probing contract](https://ffmpeg.org/doxygen/8.0/group__lavf__decoding.html).

### Recognizing transport streams, and the `.ts` hazard

Transport streams are ordinary, valid video. A collection may legitimately contain nothing else,
and such files belong in the organized video folder like any other supported video. Their
extensions are already packaged video extensions, so they are already recognized and organized like
any other supported video rather than treated as an anomaly.

One constraint makes this extension unlike the others: **`.ts` is also the conventional extension
for TypeScript source files.** A tool that trusts the extension alone would sweep source code into
a video folder.

Measurement corrected three assumptions recorded here earlier, and the corrections matter more than
the original wording did. Transport-stream extensions are **already** packaged video extensions, so
recognizing them is neither a configuration change nor a classification-policy change. The local
content signature cannot be the sole positive authority for recognizing genuine transport-stream
content: the system content-signature utility carries a transport-stream magic rule but misses
common encoder output that emits the
service description table ahead of the program association table, so a genuine transport stream is
frequently unrecognized. The extension must therefore keep its classification weight, and a
confidence-gated container probe supplies stronger evidence later during validation.

The hazard was real and was an active defect rather than an open design question: a non-media file
bearing one of these extensions was classified as video, probed, and reported as a decode error at
failing exit status. That defect is fixed. A meaningful non-media content signature now outranks a
media extension during validation discovery, so such a file is reported as a warning-severity
naming mismatch, is never probed or decoded, and does not fail the run. The rule is deliberately
narrow and does not require the extension to lose its weight for genuine media, which is why a
genuine transport stream named `.ts` is still classified and validated as video. ADR 0078 records
the decision. Container-family detection builds on this corrected discovery behavior.

### Correcting a false extension

Correcting an extension changes no bytes, is trivially reversible, and is the safest possible
remediation. It should be a **separate narrow command**, not an option on the deterministic
renamer: the two change different kinds of truth, since renaming decides what a file is *called*
while correction decides what a file *claims to be*, and folding them together would let one
silently perform the other.

The safe order is validate, then correct extensions, then organize, then rename, so that every
later stage sees a file whose name no longer lies and the deterministic renamer never has to
preserve a false extension. The maintainer promoted this work to version 0.5.9 as the separate
`pymo correct-extensions COLLECTION` command.

Version 0.5.9 implements those constraints through fresh stable-descriptor Pillow
verification plus full frame decoding, extensionless ffprobe evidence, immutable packaged
canonical/synonym maps with exact mapped-or-protected coverage, dry-run/apply/undo, a distinct
journal tool ID carrying ordinary rename actions, existing collision naming, and stable target
rehashing. Version 0.5.9 preserved valid synonyms. TIFF-derived and camera-raw images, shared
MOV/MP4/3GP and Matroska/WebM demuxer families, audio-capable ASF/Ogg/RealMedia families, raw MPEG
elementary streams, weak probes, unsupported or corrupt media, meaningful non-media content, and
custom classification extensions have no correction authority. Extensionless conclusive media may
receive a canonical suffix. The command protects `dups`, consumes no validation cache evidence,
and fails before state when discovery or evidenced file state changes. ADR 0082 owns the accepted
implementation decision. Independent review, hosted pull-request and exact-main checks, merge,
annotated tag, release checks, and isolated installation all passed for the released version.

### What an isolation folder would mean

`pics`, `vids`, and `dups` established a pattern: move a file aside within the collection, never
delete it, record the move in the append-only journal, keep it reversible, and keep reporting it.
Extending that pattern to damaged media is plausible but is **not decided**, and the naming
exploration below is recorded so it is not repeated from scratch.

The candidate principle is **one folder per disposition, not per operation.** `dups` is fed by two
different commands with different matching rules and shares one folder, splitting by media type
rather than by which finder produced the file, because both produce the same disposition:
redundant, removable after evidence. Where dispositions genuinely differ — particularly in how
dangerous it is to empty the folder — separate folders are justified on the same reasoning.

A second candidate principle is that **isolation is only for files proven not-good.** Anything
unproven should stay in the active folders with a standing warning, because removing possibly
perfect media from active use is a worse error than a noisy report.

Applying both principles, a folder asserting data loss would need to *exclude*:

- **undecodable but unproven** files, such as a destroyed header or an unreadable index. The tool
  can prove it cannot decode them; it cannot prove data is gone, and a specialist tool may recover
  them entirely. Asserting loss here would be a false claim.
- **unsupported formats**, where the format is recognized but the local runtime has no decoder.
  Nothing is wrong with those files.
- **merely mislabeled** files, which are healthy and need only a rename.

If undecodable-but-unproven media should also be shelved, it requires its own folder and an honest
name meaning *cannot be verified* rather than *is broken*. That is a separate decision.

Names considered for the proven-loss folder, with the reasoning: `errs` and `fail` describe the
event or the report rather than the file's condition; `bugs` belongs to software defects, not
media; `warn` is a severity and the wrong one; `junk` implies worthlessness and invites deletion of
files that must never be deleted automatically; `dead` implies unopenable, which is untrue of a
file that still renders most of its content; `lost` reads as missing files rather than damaged
ones; `gaps` fits truncation but not corruption. `loss` describes the condition itself, is accurate
for both partial and total damage, claims nothing about worth, and carries permanence. It is the
leading candidate but is not adopted.

Names considered for a folder holding originals superseded by a byte-changing operation: `orig`,
`prev`, `past`, `hist`, `asis`, `fixd`, `muxd`, and `redo`. `redo` must be rejected outright
because the tool already exposes `--undo` on every mutating command and a `redo` folder would read
as an operation queue. `fixd` and `muxd` are precise about the operation but narrow, and would
multiply as operations are added. `prev` and `asis` stay accurate across any operation but say less
about why the file was kept. No selection is made.

### Byte-changing remediation and its preservation consequences

Any operation that changes bytes creates a preservation question, and one case is easy to get
wrong.

Repairing a truncated image in place would be **strictly worse than leaving it broken**. The
repaired file has different bytes, so under directional verification the original stream becomes
absent — and it cannot be rescued by the exact displayed-image layer either, because the *source*
file is precisely the one that fails to decode, and a source that cannot be decoded can never
receive an exact-pixel claim. The result would convert a reported health finding into an
unaccounted byte stream.

Two candidate resolutions, neither adopted:

1. **Retain the original** in a dedicated folder, with the journal recording the lineage. Simple,
   consistent with the existing pattern, and requires no new evidence type.
2. **Prefix containment as evidence.** A file repaired by appending a terminator contains the
   original byte stream as an exact leading prefix, which is cheaply provable and would let
   verification account for the original without retaining a second copy. This would be a genuinely
   new evidence layer needing its own contract, algorithm identifier, and ADR, and should not be
   adopted merely to save storage.

For container conversion specifically, the existing layered contract already models the outcome
correctly and needs no new machinery: if the original is retained its bytes are still present and
the byte layer accounts for it, and if the original is discarded the strict decoded-playback layer
represents it instead, separately and honestly, without claiming container bytes or metadata
survived. The unresolved question is not verification but **primacy** — for a conversion the
original is authentic and fully valid while the derivative merely plays in more software, so it is
genuinely unclear which of the two belongs in the organized media folder and which belongs aside.
That question does not arise for a repair, where the repaired file is unambiguously the better one.

### Test evidence for the shipped detection work

Synthetic fixtures only, generated at test time and removed afterwards: a short clip muxed into a
transport stream but named `.mp4`; the same clip in Matroska named `.mp4`; correctly named `.mp4`,
`.mov`, `.mkv`, and `.ts` controls that must produce no finding, with the `.mov` control
specifically proving the shared MP4/MOV family does not false-positive; and a raw MPEG elementary
stream named `.mpg`, which must also produce no finding because it probes as an elementary-stream
format at low confidence and would otherwise be accused falsely. A non-media file bearing a media
extension belongs to the separate classification-severity release that precedes this work, not to
detection. Fixtures must use FFmpeg's native encoders rather than `libx264`, which finding CI-004
established is absent from the Fedora CI image; `.webm` cannot be produced by a native encoder at
all and must not be used as a fixture, so rename a Matroska instead. Reporting must create no
media, action history, duplicate tree, or cache state.

### Open questions

- Should damaged media be isolated into a folder at all, or reported in place indefinitely?
- If isolated, does undecodable-but-unproven media get its own folder separate from proven loss?
- For a container conversion, is the authentic original or the widely playable derivative the
  primary file in the organized folder?
- Is prefix containment worth adopting as a preservation evidence layer, or does retaining an
  original make it unnecessary?
- Should a partially readable file whose surviving content is still viewable be isolated at all,
  given that only the maintainer can judge whether the surviving portion is worth keeping?

## Duplicate finalization and collection history

Duplicate detection and isolation must remain non-deleting. A later
finalization command may deliberately dispose of reviewed content, but it needs
a stronger contract than an `--apply` option on either duplicate finder:

- require a complete dry-run inventory and reject untracked additions or an
  action-journal state that cannot explain the review tree;
- prefer moving the review tree to an explicit quarantine outside the working
  collection, leaving permanent deletion as a later and separately confirmed
  boundary;
- require fresh directional preservation evidence for the simulated
  post-finalization collection, and define how that evidence is bound to the
  exact baseline, working namespace, and time of finalization;
- state prominently that disposal makes the corresponding duplicate move and
  any dependent earlier runs impossible to undo unless the bytes are restored;
- append a durable irreversible event to the portable journal even though it
  has no inverse, recording what pymo established and did without implying that
  journal replay can recover deleted bytes; and
- support a path-private collection-history synopsis, similar in purpose to a
  concise version-control log, which distinguishes committed reversible runs,
  undo runs, quarantines, and irreversible finalization events.

[ADR 0087](adrs/0087-operator-first-migration-roadmap.md) promotes an honest
retained-in-place duplicate disposition into version 0.6.8,
same-filesystem managed quarantine into 0.6.9, and explicit cross-filesystem
quarantine into 0.7.0 under the revised boundary in [ADR
0105](adrs/0105-end-v0.6-at-single-filesystem-operation.md). ADR 0103 defines
the retained-in-place contract, and ADR 0106 delivers the same-filesystem
movement contract with an exact tree manifest, atomic no-replace rename,
append-only journal, recovery, and undo. ADR 0110 delivers the separate copy, publication, capacity, and
recovery protocol while retaining source duplicates. It does not implement
source deletion or claim filesystem metadata preservation.
Permanent deletion remains research and is not implied by any quarantine
workflow.

Ordinary migration verification continues to describe the physical target that
actually exists, including media under `dups`; silently excluding that tree by
default could hide that it contains the only representative of unique content.
Version 0.5.10 implements the separately promoted
`--simulate-without-dups` mode under ADR 0083. It freshly inventories the
physical destination review tree, reports it separately, excludes those regular
files only from counterfactual destination evidence, performs no writes, and
labels every verdict simulated. A non-complete result blocks quarantine review;
a simulated complete result still requires retained quarantine plus ordinary
fresh post-move verification. Version 0.6.8 integrates the simulation into an
honest retained-in-place outcome without weakening ordinary verification.
Version 0.6.9 adds the separate same-filesystem managed move and immediate exact
retained-tree proof; version 0.7.0 adds explicit cross-filesystem retained
copying with verified publication and strict artifact accounting.

[ADR 0109](adrs/0109-migration-readiness-and-manual-retirement.md) clarifies
that cross-filesystem retention must preserve source media and report copying
separately from source retirement and reclaimed space. ADR 0110
makes that retained-source state explicit. Metadata inspection/export and
rescue-copy automation remain separate capabilities; until implemented, manual
review and a separately verified copying procedure must satisfy the readiness
requirements or production must wait. Queue reporting cannot close those gaps
by itself, and repeated pilots are not a substitute for resolving them.

## Migration orchestration and queues

Version 0.5.11 implements the promoted single-collection coordination boundary.
It owns one declared unchanged baseline and one working collection, the staged
sequence in [MIGRATION.md](MIGRATION.md), restartable stage state, explicit
human checkpoints, and one opt-in private log directory. It does not
rescue-copy media, create baseline/working trees automatically, quarantine or
delete media, hide a child command's status, or treat prior evidence as
current. Each mutating stage retains its own preview and explicit apply
boundary. Its private restart state records workflow attempts but never replaces
fresh evidence, action history, or the external migration tracker.

Operational trials confirmed that a human should not have to re-enter the same
coordinator shape for every stage or remain present merely to advance routine
success. [ADR 0088](adrs/0088-safe-migration-operator-loop.md) implements that
bounded foreground loop in 0.6.0 without crossing a decision and conservative
terminal-only checkpoint questions in 0.6.1. Version 0.6.5 implements exact
pre-authorized unattended execution, but operational acceptance still required
manual construction of its private policy from a separately reviewed run. [ADR
0108](adrs/0108-author-reviewed-unattended-policies-before-queues.md) promotes
reviewed policy authoring into version 0.7.1 before a queue can depend on those
policies. ADR 0087 promotes manifest planning through queue reporting and
measurement before bounded scheduling. ADR 0122 inserted per-collection
analysis in 0.7.6. [ADR 0125](adrs/0125-image-coverage-before-performance.md)
places image coverage next, followed by measured scheduling in 0.8 and
verified transfer into an empty destination in 0.9.

ADR 0112 implements the retained-in-place authoring path released in v0.7.1;
ADR 0113 records its verified release boundary. ADR 0114 implements the v0.7.2
released queue declaration checks without execution, media/capacity evidence,
or authority creation; ADR 0115 records the verified release boundary.
ADR 0116 implements released sequential execution. ADR 0118 implements released
explicit recovery; ADR 0119 records its release boundary. ADR 0120 defines
historical queue reports, released under ADR 0121.
Future managed-quarantine identities cannot be predicted without mutation;
a compatible authoring contract for that topology remains an explicit open
question. Existing exact schema-4 quarantine checks are not weakened.

The policy-authoring implementation must plan against the exact target that
will later run unattended. It needs a zero-media-mutation representation of
every deterministic namespace transition so later validation, duplicate,
disposition, and final-verification expectations are derived from the same
descriptor-pinned bytes rather than borrowed from another root or guessed from
aggregates. A generated candidate is not consent: every root, version, option,
checkpoint decision, expected outcome, mutation-plan digest, and quarantine
binding must remain reviewable, and a distinct explicit acceptance step must
precede unattended use. A stage that cannot be modeled safely makes the plan
incomplete and cannot receive authority.

Integration of the existing queue and future copy workflow must cover:

- a declarative local manifest of source, unchanged baseline, working target,
  quarantine, and final destination rather than fragile positional queues;
- capacity and case-folded collision preflight before copying between
  case-sensitive and case-insensitive filesystems;
- resumable, no-overwrite copying with retained copy evidence instead of
  assuming `cp -R` or a Finder duplicate completed, before copying itself can
  enter the queue contract;
- explicit checkpoints before transformation, duplicate finalization, baseline
  removal, and final collection renaming;
- sequential execution by default on one physical disk, with bounded
  cross-collection parallelism only when storage topology and benchmarks show
  it will not increase contention or recovery risk; and
- restartable per-collection state whose reports remain path-private by
  default and never treat a successful prior stage as proof that current files
  are unchanged.

Automatic creation of baseline and target trees may improve usability, but
their names are policy rather than identity. The design must handle interrupted
copies, insufficient space, existing destinations, external quarantine,
cross-filesystem moves, and the fact that two copies on one device are not
independent backups.

## Organizing files beyond pictures and video

Organization currently sorts pictures into `pics`, videos into `vids`, and deliberately leaves
every other file at the collection root untouched. That behavior is correct and must remain the
safe default. Local use of rescued collections surfaced ordinary text and markup documents sitting
at the root alongside media, which raises the question of whether categorization should eventually
extend past the two media kinds.

The direction is accepted as potentially useful. No design exists, and none should be invented
before the maintainer has a clear picture of the categories worth having.

Constraints any future design must satisfy:

- **Tool-owned state is never categorized or moved.** The collection action log, the derived cache
  and its lock, staging databases, collection configuration, and explicitly requested log files are
  pymo's own artifacts. Packaged ignore defaults already protect them and must continue to.
- The four-character folder convention would need a vocabulary for any additional category, and
  each new folder inherits the same protection, collision, verification, and undo obligations that
  `pics`, `vids`, and `dups` already carry.
- Categorization must keep using content-signature-first classification with extension fallback,
  never extension alone, exactly as media classification does today.
- Files that remain unknown or ambiguous must keep their current behavior of staying at the root
  untouched. A catch-all folder that silently absorbs anything unrecognized would be worse than
  the present honest default.
- Adding a category in a later release changes where an already organized file belongs. The undo
  contract is driven by recorded actions rather than current policy, so recategorization must not
  retroactively reinterpret history.

Open questions: which categories genuinely earn a folder; whether documents belong in a media
collection tool at all or are better left alone; whether a catch-all is ever desirable; and how a
newly added category should treat files a previous release already left at the root.

## Persistent diagnostic logging

Collection-local diagnostic logs are useful acceptance and operational
evidence, but making them automatic would reverse the current privacy decision
that persistent path-bearing output is opt-in. It would also create state for
commands whose contract is report-only, complicate read-only collections and
two-root migration verification, and require the log itself to be excluded
consistently from scan, validation, mutation, and preservation scope.

Version 0.6.6 resolves the logging-surface and threshold portion through
[ADR 0099](adrs/0099-separate-logging-surfaces-and-levels.md). Console and
explicit diagnostic or migration-stage files have independent conventional
thresholds; ordinary persistent diagnostics remain opt-in and append-only; and
pymo performs no automatic rotation, pruning, replacement, or deletion.

Version 0.6.7 resolves the visibility-profile and default-privacy comparison
through [ADR 0101](adrs/0101-visibility-and-privacy-profiles.md). Explicit
`full`, `private`, and `quiet` profiles compose existing console and disclosure
controls while the default remains console `INFO`, explicit-file `INFO`, and
deliberate path disclosure only. A `--debug` alias was declined because debug
severity, verbose compatibility, and full path disclosure are distinct choices.

Automatic coordinator diagnostics remain research because any default must
define locking, failure policy, filename privacy, ownership for a two-root
command, and whether a read-only command may create state at all.

## AI-tool repository coordination

**Resolved by [ADR 0077](adrs/0077-multi-assistant-coordination.md).** `AGENTS.md`
is the single authoritative instruction file; a tool-specific entry point is
navigational rather than normative. Assistant branches carry a `claude/` or
`codex/` prefix; ADR numbers are reserved when a branch starts and re-checked
against the target branch before merge; each release has one owner and one
reviewer, with the reviewer reporting findings rather than committing to the
branch; evidence and tests settle technical disputes while the maintainer is the
final product and policy tiebreaker; and any tool-specific local handoff stays
outside Git when it contains private acceptance data.

One part was deliberately left unresolved rather than decided. A common `.ai`
directory with `.claude`/`.codex` symlinks was considered and not adopted:
symlink behavior, host-tool discovery conventions, POSIX portability, and
conflicting generated settings are all unexamined, and none of them need to be
settled while a delegating entry point per tool works. Revisit only if a future
host tool cannot be served that way.

## Still-image coverage

[ADR 0126](adrs/0126-still-image-coverage.md) separates filename policy from
decoder evidence. Synthetic cases include JPEG data with a HEIF suffix,
truncated JPEGs, distinct encodings with equal pixels and unavailable decoder
registration. A locally generated HEIC color tile also exercised the missing
decoder path. A generic HEIF container signature establishes no claim about
its frames. [ADR 0133](adrs/0133-canonical-extensions.md) requires a JPEG
or GIF signature and full matching decode before correcting either protected
suffix. Native HEIF decoding remains separate.

A synthetic APFS comparison exercised case-sensitive and case-insensitive
volumes. The existing atomic no-replace primitive changed a single suffix
spelling on both. On the insensitive volume both path lookups continued to
succeed after the rename. Directory spelling distinguished the applied and
unapplied states. Interruption tests on either side of the rename restored
the exact original name. A second entry must remain a collision even when
two names point at the same inode.

## GIF playback

Synthetic images showed why decoder success alone is insufficient. Pillow
could display a final frame without the last compressed byte. Check the
end code, expansion length and trailer independently. FFmpeg-generated
sequences also demonstrated a single zero padding byte after a byte-aligned
end code. Preserve that case. Bind the original per-frame controls because
a decoder can carry a previous disposal method into a frame marked zero.
See [ADR 0128](adrs/0128-gif-playback.md) and the
[GIF89a specification](https://www.w3.org/Graphics/GIF/spec-gif89a.txt).

## CI timing

[ADR 0129](adrs/0129-v0.7.8-release-truth.md) documents two macOS timeouts.
Hosted run `52919869251` also spent 369 seconds on Ubuntu native packages.
Its retry used 26 seconds. Keep setup times separate from test timings.
A faster retry alone cannot demonstrate a code improvement.

A serial local coverage run of the 0.7.8 release records tree with a
temporary APFS volume passed 1,001 cases in 411.11 seconds. Queue recovery
(81.4 s), migration (65.1 s), policy authoring (63.4 s), queue reporting
(47.2 s) and queue execution (38.8 s) dominated. These exercise real
process boundaries. Removing those boundaries would change what is tested.

A focused rerun under coverage reduced four outcome-substitution checks
from 8.11 to 3.88 seconds and two unsigned terminal refusals from 12.91 to
6.84 seconds, including setup and teardown. These are single local samples.
Compare repeat runs and cache hits before estimating hosted savings.
[ADR 0130](adrs/0130-ci-efficiency.md) describes the limits.

### What 0.7.9 changed

The local serial suite went from 411.11 seconds for 1,001 tests to 401.34
seconds for 1,012 tests. Both runs included subprocess coverage (89%),
temporary APFS storage and zero skips. The observed difference was 9.77
seconds (2.4%). One run per revision with different test counts cannot
establish a repeatable speedup.

| Module on the 0.7.9 candidate | Seconds including setup and teardown |
| --- | ---: |
| Queue recovery | 75.4 |
| Migration | 65.3 |
| Policy authoring | 63.1 |
| Queue reporting | 41.7 |
| Queue execution | 38.7 |
| Remaining suite and overhead (approximate) | 117.1 |

Those five modules consumed about 71% of elapsed time. They repeatedly
launch CLI processes. The measurements do not isolate the cost of Python
startup, imports, fixture creation, coverage or the operations themselves.

The clearest benefit was reliability. The macOS job on the release commit
finished in 605 seconds under the new 20-minute limit. An earlier 15-minute
wait for a hosted runner ended before any test started. Both macOS runs
saved cold caches. Warm-cache savings remain unknown. See the
[platform timings](adrs/0131-v0.7.9-release-truth.md).

Both 0.7.10 runs restored the macOS Homebrew download cache. The PR and
main jobs spent 38 and 39 seconds respectively installing native tools,
plus 3 and 2 seconds restoring downloads. The two previous cold installs
took 25 and 42 seconds. These samples establish successful reuse. Runner
and network variation still prevent a reliable estimate of time saved.
See [ADR 0134](adrs/0134-v0.7.10-release-truth.md) for run IDs.

### Deferred test performance experiments

Use several runs of one fixed revision per platform. Record runner queue
time separately from job time, split out native setup and compare cache
hits with misses. Report medians and spread alongside runner resources,
test counts, skips and coverage. Try one change at a time.

1. Count child processes in the five modules. Profile startup and imports
   separately from file operations and decoding.
2. Measure coverage overhead with and without instrumentation in isolated
   diagnostic runs. Keep subprocess coverage in the release gate.
3. Time setup and teardown separately. Reuse immutable synthetic inputs
   where safe. Give stateful tests independent directories, locks and logs.
4. Map repeated end-to-end cases to the guarantees they exercise. Consider
   moving redundant input combinations into unit tests only where real
   process, failure, recovery and platform boundaries remain covered.
5. Compare serial pytest with bounded `pytest-xdist` workers. Check memory,
   FFmpeg contention, fixture isolation, coverage aggregation, repeatability
   and both mandatory cross-filesystem tests on every platform.

An exploratory goal is a median full job below four minutes per platform,
excluding runner allocation. Feasibility is unknown. Keep timing out of
pass/fail checks. [ADR 0132](adrs/0132-ci-research-priorities.md) records
when to revisit this work.

## Exact video fingerprinting experiment

**2026-12-31 · synthetic microbenchmark · pymo 0.7.6 reference**

Can we compute the same exact playback fingerprint faster by changing where
we hash decoded frames and by processing independent inputs concurrently?
[ADR 0124](adrs/0124-exact-video-performance-direction.md) selects this
combination for further engineering. The shipped implementation is unchanged.

### Method

- One eight-core Apple M1, FFmpeg 9.0.1, local temporary storage. Generate
  four seconds of FFmpeg `testsrc2` at 1920 × 1080 and 30 fps, encoded with
  libx264's veryfast preset, and silent 48 kHz stereo AAC. Reuse the same
  encoded input for each job. Each job opens its own descriptor and actually
  decodes the clip. The experiment calls fingerprint primitives directly.
- The reference runs FFmpeg's SHA-256 `framehash` over normalized RGBA frames.
  The prototype streams the same raw frames into a reusable buffer and hashes
  each with Python's `hashlib.sha256`. It reads packet times, durations and
  sizes from a second FFmpeg `framecrc` output. The CRC plays no role in
  matching. The prototype uses the existing audio and final digest code.
- Measure wall time for a batch divided by completed jobs. This measures
  throughput. Individual jobs can take longer. Use four jobs for the complete
  single-worker reference and twelve for each other complete configuration.
  Run a separate frame-only comparison with twelve jobs per configuration.

### Observations

For the same 120 frames, decode alone took 0.14 seconds and RGBA conversion
with raw video output discarded took about 0.20 seconds including decode.
FFmpeg frame hashing took about 3.1 seconds including decode. These controls
point to the frame hashing and output path as the largest cost on this input.

| Complete fingerprint | Workers | Seconds per clip, batch average | Relative throughput |
| --- | ---: | ---: | ---: |
| Reference | 1 | 3.1435 | 1.00× |
| Reference | 4 | 0.9553 | 3.29× |
| Optimized | 1 | 0.8652 | 3.63× |
| Optimized | 2 | 0.5420 | 5.80× |
| Optimized | 3 | 0.4771 | 6.59× |
| Optimized | 4 | 0.4288 | 7.33× |

The separate frame-only test matched every frame hash in order. Twelve jobs
took 37.231 seconds with the serial reference and 4.746 seconds with four
optimized workers (7.84×). The complete test compared the final playback
digest, frame count and audio byte count against the reference for each job.
All matched on this input. Timing is covered by the digest. Individual
timestamps were not independently asserted.

### Limits and next experiment

The prototype assumed fixed frame dimensions and buffered timing records.
The test repeated one short clip with silent audio and did not time discovery,
cache publication, validation, file moves or verification. It provides no
whole-migration speed estimate, statistical confidence interval or production
worker default. The original prototype was exploratory. Build a reproducible
harness before using these observations to choose a default.

1. Compare serial reference, parallel reference, optimized serial and combined
   runs on the same fixtures. Repeat in varied order. Report elapsed time,
   throughput, spread, peak memory, CPU and thermal behavior, cache waits,
   storage contention and native thread counts. Separate cold and warm paths.
2. Exercise long inputs, differing pixel formats, variable frame rates,
   rotation, audio offsets, non-silent and absent audio, damaged streams,
   truncation, changing files, timeouts and cancellation. Compare individual
   timing fields as well as hashes, complete decisions and failure behavior.
3. Demonstrate bounded memory, backpressure on both output streams, local-only
   decoding and safe subprocess cleanup. Keep cache publication coordinated.
   Compare supported platforms and independent versus shared storage before
   selecting worker limits. Keep the serial path available.

### 0.8.0 reproducibility

[ADR 0135](adrs/0135-synthetic-video-benchmarks.md) adds the
[synthetic suites](BENCHMARKS.md). They separate the known-packet control
from full fingerprints, require individual frame and timing parity and
check actual cache reuse and planning on a small collection. The historical
timings above describe the original prototype. Keep results from different
harnesses separate. Use a quiet machine for the reported worker comparison
and retain the spread across rounds. Do not use throughput alone to choose
a production limit.

### 0.8.0 synthetic measurements

**2027-01-01 · Apple M1 · eight cores · Python 3.11.5 · FFmpeg and
ffprobe 9.0.1 · OpenSSL 3.6.3 · local temporary storage**

Ran [the four suites](BENCHMARKS.md) sequentially after the full local
test job. Excluded exploratory trials that overlapped other work. Source
commit `a0e906a70d99e3b942b627026e5016b0b2f4fa95` matched the merged tree.
The editable build still reported the earlier development metadata for
`1e6329b`. Production source was byte-identical to 0.7.10. The code
under measurement came from the clean checkout. Verify distribution
versions separately.

#### Same bytes without decoding

For 120 reads of a single synthetic 1080p RGBA packet (995,328,000 bytes
per pass), median wall times across three rounds were 0.153 s for local
reads, 0.587 s for reads plus hashlib, 0.330 s for FFmpeg packet copy
through a drained pipe and 3.118 s for FFmpeg framehash. Both SHA-256
paths matched the known packet in every comparison. This gap persists
without decoding. It includes process and I/O differences and cannot
establish which CPU instructions were used.

#### Complete fingerprints

Each cell gives the median seconds per job and range over three batches
of twelve on the four-second H.264 fixture. Speed is relative to the
single-worker reference. All 432 jobs matched the playback reference.
The 216 streaming jobs also matched all 25,920 individual frame records.

| Workers | Reference seconds | Streaming seconds | Streaming throughput gain |
| ---: | ---: | ---: | ---: |
| 1 | 3.1330 (3.1261–3.1481) | 0.8879 (0.8742–0.9158) | 3.53× |
| 2 | 1.6437 (1.6393–1.6547) | 0.5645 (0.5531–0.5713) | 5.55× |
| 3 | 1.1598 (1.1584–1.2024) | 0.4896 (0.4866–0.4912) | 6.40× |
| 4 | 0.9473 (0.9448–0.9505) | 0.4998 (0.4983–0.5040) | 6.27× |
| 6 | 0.7907 (0.7904–0.8122) | 0.5680 (0.5409–0.5810) | 5.52× |
| 8 | 0.8279 (0.8139–0.8325) | 0.5540 (0.5432–0.5896) | 5.66× |

The one-worker control medians were 0.136 s for decode, 0.394 s including
RGBA pipe transport, 3.083 s for the reference video signature, 0.826 s
for streaming, 0.043 s for audio and 0.0016 s to read and hash the
encoded file. The timings overlap. At three and four streaming workers
the median wall batches used 27.00 and 28.98 CPU seconds respectively.
The small throughput difference favors testing both counts. More workers
did not help. The eight-worker batch also has a partial final wave.
The original exploratory 7.33× result did not repeat in this run. The
implementations and trial designs differ. The cause of that difference
remains open.

For the seven-input matrix (18,377 frames per pass) wall times were
22.97 s and 10.84 s for the one- and four-worker reference, 6.35 s and
4.70 s for streaming. The four-worker combination reached 4.88× on this
single mixed batch. Both streaming passes matched every frame, timing,
audio and final fingerprint check. Only the short scaling fixture has
three rounds. Most frames in the matrix come from a low-resolution input.

Real duplicate previews on the small synthetic fixture took 0.500 s
cold, 0.241 s warm and 0.375 s after adding a different audio track in
a fourth file. New fingerprint counts were 2, 0 and 1. Reuse counts were
0, 2 and 2. All four planner comparisons agreed on the same group,
keeper and two moves. No moves were applied.

#### Next evidence

Keep the fixture-specific harness. Consider [pytest-benchmark saved
comparisons](https://pytest-benchmark.readthedocs.io/en/latest/comparing.html)
for future repeatable microbenchmarks if useful. No new dependency or
timing gate is required. Before selecting a default, repeat mixed loads,
check partially decodable inputs and measure concurrent process memory,
native threads, heat and storage contention. Report performance on other
hardware separately. These results do not predict whole migrations.

### Streaming acceptance follow-up

A generated 60-frame FFV1 Matroska file cut to two thirds of its encoded
length produced 40 framehash rows with FFmpeg 9.0.1. FFmpeg reported a
premature end at error level and returned zero. Exit status and balanced
streams alone could therefore certify a partial prefix. Both paths now
reject error diagnostics and distinguish new cache evidence from earlier
rows. See [ADR 0137](adrs/0137-streaming-video-sha256.md). This handles
reported decoder errors. Silent truncation detection remains a separate
media health question.

### 0.8.1 single-worker measurements

On an eight-core Apple M1, the reviewed candidate wheel
`0.8.1.dev3+ga0154b7bb` ran with Python 3.12.14, OpenSSL 3.5.7 and
FFmpeg and ffprobe 9.0.1. The [benchmark guide](BENCHMARKS.md) describes
the generated inputs. Both comparisons use one worker.

| Timed fingerprint work | FFmpeg framehash | Streaming SHA-256 | Speedup |
| --- | ---: | ---: | ---: |
| Four seconds of 1080p30 H.264 and AAC, median of three | 3.099 s | 0.828 s | 3.74× |
| Seven mixed clips, 18,377 frames in one batch | 22.823 s | 6.130 s | 3.72× |

For the short clip, time one fresh `derive_fingerprint` call on an open
stable descriptor per trial, using the scaling fixture. Run reference
first, streaming first, then reference first. Times ranged from 3.094
to 3.100 seconds and 0.822 to 0.835 seconds respectively. All six results
matched, including 120 frames and the decoded audio byte count.

The matrix checked each frame digest and its timing, decoded audio and
the complete playback fingerprint. The timed streaming batch includes
record comparisons. Four-worker experiments on the same matrix took
11.087 seconds with framehash and 4.583 seconds with streaming. These
single observations cannot establish a worker default or predict
end-to-end migration time. Production uses one worker.

A separate upgrade check populated a cache with the 0.8.0 wheel using
three generated files with two distinct byte identities. The new wheel
retained both historical payloads, recomputed two identical clean results
under the stricter key, then reused both on the next preview. No duplicate
directory was created. This checks reuse after upgrade independently of
the fresh fingerprint timings.

## Archive intake and lossless storage

**Exploratory only.** Reading an existing archive and creating a new one
answer independent questions. The current analyzer can count an in-scope
ZIP as a whole file and identify repeated file bytes. It does not inventory
the members or compare their contents against loose media.

### Existing archives and unknown files

- Identify recognized containers, unknown data and type disagreements.
  Preserve the original bytes even if member inspection is unavailable.
  Keep an opaque file's byte coverage separate from member coverage.
- Start with opt-in read-only ZIP listings. Report encrypted, unsupported,
  split, corrupt and nested cases. Treat declared sizes as untrusted.
  Bound member count, nesting, expanded bytes and elapsed time. Never
  automatically extract, execute or recursively scan arbitrary contents.
- A later bounded stream comparison could report exact member matches
  against loose files. Do not double-count the container and members as
  physical storage or treat a member match as permission to drop an archive.
  Any extraction design must refuse escaping paths, links, special files,
  existing targets and naming collisions.

### Optional archive creation

This experiment is parked. Revisit only if storage needs or evidence of
useful savings change. Reading existing archives is a separate decision.

Evaluate lossless compression separately from media transcoding. Compare
original loose bytes, uncompressed tar and a tar stream compressed with
[Zstandard](https://github.com/meta/zstd/blob/dev/programs/zstd.1.md).
Measure net size **after** duplicate separation, compression and restore
time, peak space, memory, random access cost and corruption impact.

In a small synthetic check, each row used a separate uncompressed USTAR
stream with regular files and minimal metadata. Zstandard 1.5.7 read each
stream from standard input. Percentages below compare the entire compressed
archive with the sum of the original file lengths, including archive overhead
in the result. Positive numbers mean fewer bytes.

| Synthetic input | Original bytes | Tar bytes | `--fast=1` bytes | Fast savings | Level 1 savings | Level 3 savings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Four-second MP4 from the fingerprint test | 2,700,117 | 2,703,360 | 2,698,815 | 0.048% | −0.029% | 0.093% |
| 12 JPEGs from that repeating test pattern | 1,134,506 | 1,146,880 | 965,722 | 14.877% | 15.538% | 16.079% |
| 12 JPEGs from synthetic noise | 19,502,805 | 19,517,440 | 19,511,743 | −0.046% | −0.046% | −0.048% |

Both JPEG sets used 1080p, three frames per second and FFmpeg quality 3.
The noise input used `nullsrc` with `noise=alls=100:allf=t:all_seed=42`.
Each set contained distinct files. All nine streams decompressed to the
original tar bytes and all member names and file contents matched. These
examples show input sensitivity. They do not predict savings on collections,
prove filesystem metadata recovery or measure throughput.

Before considering an export command, test representative data and a
verified restore to a separate empty location. Specify manifest coverage,
metadata limitations, interruption recovery and independent archive parts.
Retain the originals and report added storage while both copies exist.
Never credit projected savings as free space or use an archive as automatic
authority to retire a collection.

## Open research questions

- Which exact decoded-video normalization is most stable across FFmpeg versions
  and harmless container remuxing without collapsing meaningful timing or audio
  differences?
- Which local cache identity works reliably across filesystems while still
  reusing fingerprints after a logged move or rename?
- Should derived caches live in each collection, an application cache
  directory, or both with an explicit portability/export command?
- Which image similarity hash gives the best explainable results across crop,
  resize, recompression, rotation, and watermark cases?
- How should quality recommendations balance resolution, compression quality,
  metadata, provenance, and successful validation?
- Which report schema can power both terminal summaries and a future local GUI
  without coupling the core to one interface?
- How can `pymo scan` improve its current byte/work estimates into reliable
  elapsed-time ranges without decoding the entire collection first?
- Do representative internal-drive and external-drive benchmarks justify a
  bounded process pool for full FFmpeg fingerprints, despite FFmpeg's own
  threading and likely disk contention?
- Which hardware and workload signals can choose conservative worker counts
  across macOS, Debian-family Linux, Red Hat-family Linux, and WSL, and what
  oversubscription threshold should trigger a warning for a manual override?
- Does profiling on representative collections expose a Python CPU hotspot
  that justifies Cython, Rust, or another native accelerator after accounting
  for binary portability, build complexity, maintenance cost, and the time
  already spent inside Pillow, hashing libraries, SQLite, and FFmpeg?
- What is the safest metadata-undo representation for formats where ExifTool
  may rewrite container structures even when logical tags are restored?
- Which local visual-language model is appropriately licensed, compact, and
  accurate enough for optional filename suggestions?
