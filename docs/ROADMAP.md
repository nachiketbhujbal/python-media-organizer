# Roadmap

This is the delivery plan for `python-media-organizer`. It records work that
has been promoted from [research](RESEARCH.md) into an intended release.
[CHANGELOG.md](CHANGELOG.md) records what actually shipped. Plans can move as
evidence changes. Released entries remain as a compact status and sequencing
ledger, while the changelog and handoff hold the detailed shipped behavior.

## Release map

**Released through 0.8.1.** The [single-worker implementation](adrs/0137-streaming-video-sha256.md)
passed [release verification](adrs/0138-v0.8.1-release-truth.md).
Next, evaluate bounded parallel execution against this baseline.
[ADR 0130](adrs/0130-ci-efficiency.md) updates the timing. [ADR 0125](adrs/0125-image-coverage-before-performance.md)
sets the broader sequence. [ADR 0124](adrs/0124-exact-video-performance-direction.md)
sets the requirements for optimized hashing and configurable workers.
Later patches may move as evidence changes.

| Release line | Operator goal | Success criterion |
| --- | --- | --- |
| 0.7.7–0.7.10 | Stabilize CI and close gaps in image handling | Explain comparison coverage and correct names only with verified evidence |
| 0.8.x | Speed up the existing workflow | Preserve exact decisions with measurable gains on representative workloads |
| 0.9.x | Start with a source and an empty destination | Interrupt, resume and verify a transfer without changing the source |
| 0.10.x | Maintain a migrated collection | Preview, apply and undo targeted updates without recopying |
| 0.11.x | Review duplicates and damaged files | Explain retained variants, recoverability and actual storage use |
| 1.0 | Rely on stable commands, reports and recovery | Demonstrate the documented contracts across supported platforms and upgrades |

### Planned patches

Review each collection independently under [ADR 0109](adrs/0109-migration-readiness-and-manual-retirement.md).
Defer an unproven optimization without delaying an independent fix.

#### 0.7.x — Stabilize CI and finish image coverage

| Slot | Focus | Acceptance question |
| --- | --- | --- |
| 0.7.7 (released) | HEIC, HEIF and JPEG variants | Distinguish unsupported HEIF, JPEGs with misleading names and supported JFIF. Review protected-name policy separately before expanding automatic corrections. |
| 0.7.8 (released) | GIF | Validate every frame, compare timing, disposal and loops and preserve unsupported cases for review. |
| 0.7.9 (released) | Hosted CI reliability | Bound setup, measure expensive tests, reuse safe fixtures and require both real cross-filesystem tests on all platforms. |
| 0.7.10 (released) | Canonical extensions | Normalize verified spellings by default, allow preservation of valid aliases and correct only proven JPEG and GIF under HEIC or HEIF names. Verify exact undo. |

For image comparisons reconcile inventory, eligible, compared, excluded and
skipped counts. Keep complete byte evidence usable when decoded comparison
is partial. Preserve originals and require fresh evidence for corrections.

The [0.7.7 implementation](adrs/0126-still-image-coverage.md) covers
misleading names, supported JPEG synonyms, missing decoder support and
damaged files. [ADR 0133](adrs/0133-canonical-extensions.md) defines the narrow correction exception.

#### 0.8.x — Performance and resource use

| Slot | Focus | Acceptance question |
| --- | --- | --- |
| 0.8.0 (released) | [Reproducible benchmarks](BENCHMARKS.md) | Measure generated clips, hash controls, worker scaling, cache behavior and planning. |
| 0.8.1 (released) | Optimized SHA-256 | Match reference timing, frame and audio data and group decisions with one worker. Reject reported decode errors even on successful exit. |
| 0.8.2 | Configurable parallel fingerprinting | Combine the optimized path with bounded independent workers. Keep a serial fallback, coordinated cache publication and deterministic actions. |
| 0.8.3 | Adaptive limits | Measure how native threads, memory, thermal pressure and shared devices affect safe worker selection. Preserve manual limits. |
| 0.8.4 | Validation and verification | Profile repeated reads and no-op stages. Keep final verification fresh and failure detection intact. |
| 0.8.5 | Cache efficiency and reporting | Improve publication costs and progress estimates. Reconcile reused, computed and actually persisted results, including disabled writes. |
| 0.8.6 | Conditional cross-collection scheduling | Measure contention before overlapping authorized jobs or warming a later cache. Keep sequential execution by default. |

**Review after 0.8.2.** Compare sustained throughput, damaged input behavior
and complete decisions against the reference before considering further
migrations. Correct misleading diagnostics as soon as practical.

**Archive creation is parked.** The initial results do not justify further
compression work in 0.8.x. Retain the [research notes](RESEARCH.md#archive-intake-and-lossless-storage)
in case the storage requirements change. Reading existing archives remains
a separate future capability.

#### 0.9.x — Native transfer into an empty destination

| Slot | Focus | Acceptance question |
| --- | --- | --- |
| 0.9.0 | Read-only transfer plan | Check root identities, requested destination name, peak capacity, case collisions, conflicts and metadata limitations before writing. |
| 0.9.1 | Verified copy | Create the destination exclusively on explicit apply, preserve the source, publish without replacement and verify file counts and bytes. |
| 0.9.2 | Interrupted copy recovery | Resume only the exact recorded transfer. Preserve partial work and stop on changed inputs, missing devices or unrelated destination contents. |
| 0.9.3 | End-to-end migration | Connect verified copy to the existing organizer, duplicate review and fresh final verification. Preserve the existing baseline/working invocation and checkpoints. |

During transfer planning, identify archives and unknown inputs separately.
Preserve each as an opaque file by default. Report whether its contents
were examined. Start with a read-only ZIP inventory proposal. Keep extraction
and comparisons inside archives subject to separate safety review.

The first design copies then organizes. Writing directly into the final
layout remains an experiment until it can provide equivalent recovery,
collision handling and verification. Existing `migrate` still requires a
prepared working copy. Each new mutation boundary needs its own decision.

#### 0.10.x — Collection maintenance

| Slot | Focus | Acceptance question |
| --- | --- | --- |
| 0.10.0 | Collection history and assessment | Explain past versions, reversible actions, unresolved findings and evidence that has gone stale. |
| 0.10.1 | Targeted maintenance preview | Compare current conventions with the existing destination. Plan only necessary corrections and leave the review tree untouched. |
| 0.10.2 | Reversible maintenance | Apply a reviewed plan, journal, recover, undo and reverify it. A second preview should be empty. Limit claims when the original is unavailable. |

#### 0.11.x — Disposition and recovery

| Slot | Focus | Acceptance question |
| --- | --- | --- |
| 0.11.0 | Duplicate disposition review | Separate identical bytes from encoding or metadata variants, require a current simulation, track retained copies and verify the actual result after an operator decision. |
| 0.11.1 | Damage remediation planning | Distinguish corruption from unsupported data. Offer actionable guidance and design reversible isolation separately. |

Permanent deletion and byte-changing repair remain outside this plan.
Neither simulation nor a same-device move establishes reclaimed space.

#### Optional later work — Lossless archive export

If measurements justify a separate feature, preview a size estimate, create
an opt-in archive outside the live collection, restore it into an empty
location and compare it with the original manifest. Keep originals in place.
This has no assigned release and is independent of 1.0 readiness.

#### 1.0 — Stability criteria

Prove clean installation, upgrades, interrupted recovery, conflict handling,
exact duplicate decisions and fresh preservation checks on supported systems.
Document compatibility for CLI behavior, report schemas, cache invalidation
and journal interpretation. Publish a task-oriented guide and tested recovery
examples. Further minor lines can precede 1.0 if needed.

**Ongoing engineering.** Track CI setup and suite time separately. Defer
[test performance experiments](RESEARCH.md#deferred-test-performance-experiments)
under [ADR 0132](adrs/0132-ci-research-priorities.md). Retain platform coverage
and the required quality gate. Maintain reproducible performance comparisons outside
timing-sensitive pass/fail checks. Keep downstream trackers independent of
the public package through versioned, path-private reports.

See [longer-term work](#later-promoted-work) for optional capabilities beyond
these milestones. A graphical interface, similarity search and local AI are
not prerequisites for 1.0.

## Release policy

- Each patch has one primary purpose and remains independently testable and
  revertible.
- Documentation, tests, and an ADR land with the behavior they describe.
- A patch may contain tightly coupled corrections discovered while testing its
  primary change, but unrelated work moves to another patch.
- A new minor release introduces a coherent subsystem or an intentionally new
  compatibility boundary. Pre-1.0 does not mean that patch releases may remove
  or silently redefine existing interfaces.
- Release tags are cut only after the locked quality, test, coverage, build,
  installation, privacy, and repository-cleanliness checks pass.

## Version 0.1 foundation

| Version | Primary purpose | Acceptance boundary | Status |
| --- | --- | --- | --- |
| 0.1.0 | Installable safety-first toolkit | Package organization, deterministic renaming, exact image/video duplicate isolation, privacy-conscious logging, synthetic and real-FFmpeg tests, and collection-named append-only action history behind the `pymo` CLI without changing dry-run, no-overwrite, or reversible-operation guarantees. | Released |
| 0.1.1 | Reproducible packaging | Use uv and a committed lockfile for development, Hatchling for standards-compatible builds, hatch-vcs for Git-tag-derived versions, and installed distribution metadata for runtime version reporting. | Released |
| 0.1.2 | Shared ignore configuration | Apply validated packaged TOML ignore defaults across every forward command, allow additive collection or explicit configuration, protect ignored state from analysis and mutation, and reject invalid policy before mutation. | Released |
| 0.1.3 | Policy and collection architecture | Move adjustable classification, rename, inspection, and timeout policy into frozen typed configuration; centralize fixed collection paths; remove mutable command/logger globals; and preserve all existing behavior with expanded tests. | Released |
| 0.1.4 | Explicit ignored-path review | Keep ignored names private by default and under `--verbose`, while adding deterministic collection-relative disclosure only through explicit `--show-ignored` across forward commands. | Released |
| 0.1.5 | Compatibility deprecation boundary | Warn for CSV organizer undo and manifests, grouped image-output migration, no-op image recursion, and the fixed action-log filename while retaining their complete v0.1 behavior and announcing removal in v0.2.0. | Released |

## Version 0.2 inspection and hardening

| Version | Primary purpose | Acceptance boundary | Status |
| --- | --- | --- | --- |
| 0.2.0 | Collection scan and v0.2 compatibility boundary | Add path-private text/JSON collection inventory, optional same-size checksum analysis, bounded scan classification, and resumable exact-video fingerprints; remove every interface deprecated in v0.1.5 while preserving current JSONL history, exact matching, dry-run, collision, and undo guarantees. | Released |
| 0.2.1 | Runtime and progress observability | Report privacy-safe command elapsed time, opt-in console timestamps, timestamped explicit log files, observed file/data rates and ETA, long-decode heartbeats, and configurable progress intervals without disturbing structured JSON. | Released |
| 0.2.2 | Engineering review and quality gates | Establish the adversarial review and ADR ledgers, lock Ruff, Black, mypy, coverage, and pre-commit checks, resolve findings exposed by those gates without behavior changes, and document the POSIX action-locking boundary. | Released |
| 0.2.3 | Action-journal and move safety | Parse schema-1 history as a strict fail-closed lifecycle, reject unsafe or substituted journals, require stable file identities, use descriptor-relative atomic no-replace moves, and refuse cross-filesystem or raced destinations. | Released |
| 0.2.4 | Exact-media analysis hardening | Bind image/video conclusions to stable regular-file state, revalidate duplicate groups and retained originals through commit, conservatively skip changed or malformed media, fail early on invalid cache data, and resolve FFmpeg only when comparison work exists. | Released |
| 0.2.5 | Stable scan and interruption reporting | Exclude changing files from scan facts, distinguish changed from unreadable entries without path disclosure, return status 130 for interruption, and retain observed final runtime reporting on interrupted or unexpected stops. | Released |
| 0.2.6 | Staged command architecture | Separate discovery, analysis, cache, grouping, planning, apply, verification, and report construction into typed testable stages; consolidate shared duplicate policy; and include CLI subprocesses in coverage without changing public behavior. | Released |

## Version 0.3 stabilization

| Version | Primary purpose | Acceptance boundary | Status |
| --- | --- | --- | --- |
| 0.3.0 | Report-only validation | Add standard image/video structure checks and optional full frame/stream decoding over any collection layout, with path-private reports, explicit filename opt-in, health exit status, and no mutation, cache, or action-history writes. | Released |
| 0.3.1 | Validation safety and privacy | Surface unreadable traversal, keep collection roots and native diagnostics private, validate core stream facts, and make concurrent change take precedence over a corruption finding. | Released |
| 0.3.2 | Staged validation architecture | Separate discovery, directory policy, media inspection, stream policy, execution options, and report construction into typed testable stages without changing schema 1 or CLI behavior. | Released |
| 0.3.3 | Descriptor-pinned validation | Pin classification and image/video decoder reads to stable collection-relative no-follow descriptors, rejecting path or parent substitution and reporting concurrent replacement as changed. | Released |
| 0.3.4 | Documentation map | Separate research from scheduled work, centralize durable engineering docs, and record the small-release policy. | Released |
| 0.3.5 | Complete scan advice | Recommend rename whenever non-canonical source media exists, while retaining the safe organize-before-rename order. | Released |
| 0.3.6 | Continuous integration | Run the locked quality and test gates on branches, pull requests, `main`, and release tags; document the branch and release workflow. | Released |
| 0.3.7 | Actions cost control | Run the complete platform matrix automatically for pull requests and `main`, retain manual dispatch, remove redundant branch/tag runs, and cap job duration. | Released |
| 0.3.8 | Video read safety | Descriptor-pin exact-video discovery, probing, hashing, and fingerprint inputs without changing duplicate semantics. | Released |
| 0.3.9 | Main protection prerequisite | Record the private-Free protection limitation and the exact no-bypass ruleset to activate after Pro or a public transition. | Released |
| 0.3.10 | Image read safety | Descriptor-pin exact-image candidate opens and displayed-pixel reads without changing duplicate semantics. | Released |
| 0.3.11 | Cache read safety | Descriptor-pin read-only SQLite cache access beneath the collection and fail closed on pathname replacement. | Released |
| 0.3.12 | Cache write durability | Serialize writers and publish validated cache updates atomically without following or modifying a substituted path. | Released |
| 0.3.13 | Progress cadence | Eliminate repeated forced progress rows and make count-based output stable across fast and slow work. | Released |
| 0.3.14 | Heartbeat and ETA | Distinguish active-item heartbeats from completed-work progress and suppress unstable ETA until enough observations exist. | Released |
| 0.3.15 | Stage timing | Report discovery, probing, fingerprinting, planning, apply, and verification durations independently. | Released |
| 0.3.16 | Cache wording | Make hits, misses, newly persisted records, and no-cache behavior unambiguous. | Released |
| 0.3.17 | Concise summaries | Add `--summary` for aggregate, path-private command results without verbose group listings. | Released |
| 0.3.18 | Timestamp default | Timestamp human-readable console lines by default; add an explicit opt-out while preserving clean JSON and compatibility with `--timestamps`. | Released |
| 0.3.19 | Completion documentation audit | Align the retained release ledger, current-version references, and next-work guidance after the 0.3 stabilization. | Released |

The order may change when a safety dependency is found, but unrelated primary
purposes are not folded together merely to reduce tag count.

## Version 0.4 preservation and cache foundation

Version 0.4 first makes collection discovery and first-pass health guidance
explicitly corruption-tolerant, then introduces a shared, derived cache
service. The append-only collection action log remains the authoritative
mutation history; SQLite stays disposable and rebuildable. The service must
support analyzing a read-only source while persisting derived evidence only at
an explicitly writable cache location. This separation is a prerequisite for
migration verification: pymo must never create a cache, lock, configuration
file, or action log on a source being preserved.

| Version | Primary purpose | Intended result | Status |
| --- | --- | --- | --- |
| 0.4.0 | Corruption-tolerant evidence | Make scan report directory traversal failures instead of silently omitting them, keep per-file decode failures as validation findings without aborting the collection, recommend validation before mutation, and prove through synthetic plus local acceptance tests that corrupt, unreadable, changing, unsupported, and mismatched media remain visible rather than becoming automatic ignore rules. | Released |
| 0.4.1 | Complete filesystem discovery | Require complete recursive enumeration before organization, renaming, or undo planning; require complete flat enumeration before duplicate analysis; and fail safely without creating state when the namespace cannot be read completely. | Released |
| 0.4.2 | Entry-level discovery integrity | Require every enumerated name to resolve through no-follow metadata inspection, reject entries that disappear or change category during a walk, and prove that mutating planners create no state from a ghost directory entry. | Released |
| 0.4.3 | Shared cache core | Versioned schema, file identity, algorithm/runtime keys, migrations, and reusable service interfaces. | Released |
| 0.4.4 | Cache status | Read-only cache health, coverage, version, and stale-record reporting. | Released |
| 0.4.5 | Video cache warm | Explicitly precompute exact-video fingerprints without running duplicate planning. | Released |
| 0.4.6 | Stable hashes | Reuse carefully keyed whole-file SHA records while rechecking content before an exact move. | Released |
| 0.4.7 | Package architecture | Review package cohesion and dependency direction, establish durable subsystem boundaries—especially for cache services—and reorganize only where behavior-preserving ownership becomes clearer. | Released |
| 0.4.8 | Probe cache | Reuse validated ffprobe structure records with tool-version invalidation. | Released |
| 0.4.9 | Image fingerprint cache | Persist deterministic displayed-pixel image fingerprints for safe rescans. | Released |
| 0.4.10 | Unified cache warm | Warm selected image/video records or all supported derived records explicitly. | Released |
| 0.4.11 | Validation evidence | Record validation profile, result, file identity, runtime/tool versions, and completion time as disposable history without allowing an old healthy result to satisfy a fresh full validation. | Released |
| 0.4.12 | Explicit cached validation | Offer an explicitly named cache-assisted validation mode for unchanged files while retaining fresh reads as the default contract of `validate --full`. | Released |
| 0.4.13 | Targeted cache refresh | Recompute selected validation or fingerprint records without deleting unrelated cache evidence; reserve `--no-cache` for disabling both cache reads and writes. | Released |

Cache reuse is incremental: new or changed files add or replace only their own
derived records. Unchanged records survive collection growth. No scan command
silently creates state, and `--no-cache` remains a complete cache read/write
opt-out where supported. It never means "delete the cache." A requested
`validate --full` continues to decode current file content from scratch by
default, because cached success cannot prove that the bytes remain readable
now. Validation may write new evidence after that fresh read, while any future
reuse of prior validation results must be explicit and identity/version keyed.

## Version 0.5 migration verification

Version 0.5 promotes preservation proof ahead of optional enrichment work. The
command is directional rather than a symmetric directory diff:

```text
pymo verify-migration SOURCE DESTINATION
```

Collection-root names, relative paths, and organization are not identity. The
command must be able to account for a source file after safe moves or renames,
and it must report duplicate multiplicity separately from preservation. It is
report-only: it never changes either media tree, never appends action history,
and never writes derived state to `SOURCE`.

| Version | Primary purpose | Intended result | Status |
| --- | --- | --- | --- |
| 0.5.0 | Directional byte coverage | Inventory two stable namespace-visible trees and prove whether every readable unique source byte stream has an exact SHA-backed representative in the destination, independent of paths and filenames. Report missing, extra, duplicate-count, traversal-failure, unreadable, changing, policy-excluded, and storage facts with a machine-readable schema and health-style exit status. | Released |
| 0.5.1 | Image-content coverage | Account separately for source pictures represented by the existing exact displayed-pixel definition when a byte-identical representative is absent, without describing metadata or container bytes as preserved. | Released |
| 0.5.2 | Video-content coverage | Account separately for source videos represented by the existing strict decoded-playback definition when a byte-identical representative is absent, retaining all conservative unsupported-case boundaries. | Released |
| 0.5.3 | Preservation verdict hardening | Combine byte and declared media-equivalence layers into an explicit evidence report, perform a fresh final namespace and file-state pass, use no historical cache evidence, and reserve a complete-success verdict for runs with no unreadable, unstable, unsupported, or unaccounted source entry. | Released |

The report must distinguish at least three conclusions: strict byte
preservation, exact media-content preservation, and unproven or missing data.
Deleting byte-identical copies can preserve both bytes and content while
reducing multiplicity. Deleting a metadata-only image variant or a remuxed
video may preserve displayed or playback content but does not preserve every
source byte stream. A statement such as “100% preserved” is permitted only
with the preservation contract named and all source input readable and stable.
File-level verification cannot discover orphaned allocations or entries hidden
by filesystem corruption. It must describe its scope as namespace-visible
content and preserve recovery-tool evidence as a separate prerequisite rather
than claiming whole-device completeness.

Every report must also make its ignore and exclusion policy explicit, count
excluded entry points, and state that its verdict is relative to that declared
collection scope. A system-managed or intentionally ignored tree is not
silently reclassified as inspected or preserved merely because it is outside
normal media processing.

This subsystem verifies an already performed rescue or copy. Version 0.5.11's
`pymo migrate` coordinates only the post-copy single-pair runbook. Rescue
copying remains separate because damaged storage requires recovery-specific
policy, resumability, destination capacity checks, and a much larger mutation
boundary.

### Operational readiness gates

- Do not delay rescuing readable data from degraded storage while waiting for
  pymo. Recovery or imaging is an earlier, separate operation, and its logs or
  mapfiles are preservation evidence that pymo must not replace.
- Releases through 0.4 may analyze and safely transform a healthy working copy,
  but they do not justify deleting the unchanged baseline or reformatting the
  source on the strength of pymo alone.
- Version 0.5.0 is the earliest release for pymo-backed strict
  byte-coverage verification before content-equivalent duplicate variants are
  removed.
- Version 0.5.3 is the earliest release candidate for a complete
  pymo-assisted sign-off after organization, renaming, and reviewed duplicate
  removal. The release tag alone is not approval: the command must complete
  without unreadable, changing, unsupported, or unaccounted source input, and
  the relevant synthetic and local acceptance scenarios must pass.
- A source and destination with different case-sensitivity rules require an
  explicit case-folding collision preflight. Path-independent hashes can expose
  a lost copy after migration, but they do not make a collision-prone copy
  operation safe in advance.

The preferred acceptance setup is an unchanged baseline copy and a separate
working copy on healthy storage. pymo mutates only the working copy, then
verifies it directionally against the baseline. Keeping both on one physical
device avoids additional reads from degraded media but is not an independent
backup and requires enough free capacity for both trees and derived cache
state.

### Version 0.5 continuation

Version 0.5 delivered directional preservation verification. Its later patches
retain that subsystem while tightening evidence behavior and repository records.

| Version | Primary purpose | Intended result | Status |
| --- | --- | --- | --- |
| 0.5.4 | Coordination and planning records | Record the multi-assistant repository coordination decision in one ADR, keep its conventions in the single authoritative instruction file rather than in a tool-specific entry point, and reconcile the overlapping research and roadmap planning records so each subject has one home. Runtime behavior, packaging, configuration, and tests are unchanged. | Released |
| 0.5.5 | Media-extension classification severity | Stop reporting a non-media file that merely bears a configured media extension as a decode error at failing exit status. Let a meaningful non-media content signature outrank the extension where discovery trusted the extension alone, keep genuine media classified as media, and state the outcome for a machine where the local content-signature utility is unavailable. | Released |
| 0.5.6 | Container and extension truthfulness | Report a video whose container family disagrees with its filename extension, comparing the ffprobe demuxer family against the family implied by the extension during standard validation and reporting a distinct `container_extension_mismatch` warning at no extra probing cost, kept separate from `extension_content_mismatch` so the aggregate report can tell a misnamed container from content that is not video at all. Compare families rather than exact names so shared-demuxer pairs do not false-positive, require a confident probe so evidence too weak to accuse is ignored, accept both program-stream and raw elementary-stream families for generic MPEG extensions, keep the finding a warning that does not change exit status, and place it where a full-decode failure cannot discard it. Transport streams are already configured supported video; their classification rests on the extension unless a meaningful non-media signature contradicts it, because no reliable local content signature identifies them in practice, and ffprobe supplies the authoritative container identity at validation time. Preserve historical validation algorithms as structurally valid but stale so targeted refresh is the supported upgrade path. | Released |
| 0.5.7 | Plural architecture-decision directory | Rename `docs/adr/` to `docs/adrs/`, retain every numbered decision record unchanged, update all tracked links plus current path references, and ignore repository-local private operational state without changing runtime or package behavior. | Released |
| 0.5.8 | Public governance and contained CI | Adopt Apache-2.0 in the root license and package metadata; add privacy-conscious issue forms, a security policy, and private vulnerability reporting guidance; replace trigger-level path skipping with a fail-closed classifier plus one unconditional aggregate gate; keep ordinary branch pushes quiet; run the complete Ubuntu, pinned Fedora, and macOS gates for runtime, packaging, toolchain, or workflow changes; use an applicable lightweight gate for documentation-only changes; repeat applicable checks on the exact `main` commit; and verify tag ancestry, artifacts, and an isolated install without redundantly rerunning the full platform suite. Complete and durably record the authorized public transition, conservative Actions permissions, external-contributor approvals, issue/security settings, and no-bypass branch/tag rulesets. | Released |
| 0.5.9 | Reversible truthful-extension correction | Add `pymo correct-extensions COLLECTION`, sequenced after fresh validation and before organization or deterministic renaming. Act only on fresh descriptor-pinned content evidence with an unambiguous packaged canonical extension; fully decode every mapped image frame; require exact mapped-or-protected packaged-policy coverage; and leave valid synonyms, TIFF-derived and camera-raw images, shared or audio-capable video families, raw elementary streams, weak probes, unsupported formats, and other ambiguity untouched. Add a canonical suffix to conclusive extensionless media. Change no media bytes, preview by default, require `--apply`, use atomic no-replace collision handling, append distinct journal actions, verify applied state, and support dependency-aware undo. | Released |
| 0.5.10 | Simulated preservation without `dups` | Add zero-write `verify-migration --simulate-without-dups`. Inventory the destination review tree and report its files and bytes separately, but prevent it from satisfying destination coverage; label every verdict simulated; retain distinct byte, exact-pixel, strict-playback, multiplicity, exclusion, and uncertainty accounting; and become non-complete whenever removing `dups` would leave the declared source contract unaccounted. Do not move, quarantine, delete, cache, lock, or action-log anything. | Released |
| 0.5.11 | Guided single-collection migration | Add a production coordinator over one declared baseline/working pair and the documented runbook. Carry common options and one explicit private log directory through scan, fresh validation, initial preservation proof, extension correction, organization, deterministic renaming, duplicate isolation, simulated duplicate removal, external-quarantine confirmation, and final fresh sign-off. Preserve previews, explicit apply boundaries, real exit statuses, restartable stage state, and human checkpoints. Do not rescue-copy media, delete content, silently continue after a failed stage, or enable persistent logs by default. | Released |
| 0.5.12 | Filesystem-identity verification roots | Make standalone `verify-migration` reject a source and destination that are the same or nested physical directory through case, Unicode, or other same-filesystem aliases. Retain initial identities through strict existing-root ancestry and final endpoint revalidation, contain every guided-coordinator command-line path resolution before optional private-state creation, retain genuinely distinct case-sensitive roots, and leave report-only inventory, preservation, privacy, and zero-write behavior unchanged. | Released |
| 0.5.13 | Authoritative release-documentation reconciliation | Reconcile every current availability, review, roadmap, changelog, and handoff claim with the verified v0.5.12 release; adopt one concise public product description; and identify privacy-preserving workflow trials on existing real collections as the next evidence-gathering phase without changing runtime behavior. | Released |

Release numbers are assigned by the maintainer; this ledger records the
accepted sequence rather than promised delivery dates. Each planned row remains
unshipped until its implementation, tests, documentation, review, exact hosted
checks, tag, and installed-version proof are complete. The operational order is
captured in [MIGRATION.md](MIGRATION.md).

Everything else explored alongside this work — damaged-media isolation folders,
byte-changing repair, container conversion, remediation quarantine, and the
preservation consequences of each — remains **research rather than schedule**
and is recorded under "Media truthfulness, damage, and remediation" in
[RESEARCH.md](RESEARCH.md). None of it is approved for implementation.

## Versions 0.6 and 0.7 operator and orchestration experience

Privacy-preserving operational trials after v0.5.13 reproduced the expected
content and preservation outcomes while exposing the released coordinator as
too repetitive for long unattended work.
[ADR 0087](adrs/0087-operator-first-migration-roadmap.md) therefore makes
operator experience—not another media transformation—the version 0.6 theme.
[ADR 0105](adrs/0105-end-v0.6-at-single-filesystem-operation.md) ends that line
at the single-filesystem boundary in version 0.6.9 and continues
multi-filesystem and multi-collection orchestration in version 0.7. [ADR
0108](adrs/0108-author-reviewed-unattended-policies-before-queues.md) inserts
reviewed unattended-policy authoring before queue orchestration.

| Version | Primary purpose | Acceptance boundary | Status |
| --- | --- | --- | --- |
| 0.6.0 | Safe operator loop | Add a foreground driver over the existing restartable stage engine that automatically advances routine successful stages in one process but stops at every existing finding, mutation, duplicate-disposition, and sign-off boundary. Preserve preview-before-apply, exact child statuses, fresh evidence, and stop-on-ambiguity behavior. | Released |
| 0.6.1 | Interactive checkpoints | Keep the operator session alive at reviewed status, apply, duplicate-disposition, and sign-off boundaries; ask explicit questions; and continue only from an affirmative, context-specific answer. This completes the interactive one-invocation path without adding unattended authorization. | Released |
| 0.6.2 | Human migration synopsis | Emit a concise end-of-run account of inventory, health, transformations, duplicate isolation, potential or realized storage recovery, cache reuse, observed durations, warnings, and preservation disposition. Keep collection paths and filenames private unless explicitly requested. | Released |
| 0.6.3 | Saved invocation context and resume | Persist the already-private run binding for exact roots, log location, options, and current checkpoint so an interrupted operator can resume without reconstructing the long original command. Restart bookkeeping remains non-evidence. | Released |
| 0.6.4 | Stable migration report artifact | Define and export a versioned machine-readable report from the same typed outcome model as the human synopsis, with deterministic path-private output and explicit compatibility rules. | Released |
| 0.6.5 | Pre-authorized unattended mode | Add a deliberately explicit non-interactive policy that may cross only enumerated, pre-authorized checkpoints and stops on every unexpected finding, changed state, failed proof, or unrecognized decision. | Released |
| 0.6.6 | Logging surfaces and levels | Separate console output, durable private diagnostics, restart state, and final reports; add conventional console/file log levels and retention rules without changing path disclosure defaults. | Released |
| 0.6.7 | Visibility and privacy profiles | Add explicit full, private, and quiet profiles over existing console and disclosure controls while preserving the path-private default, opt-in persistence, legacy flags, and strict path-private report modes. | Released |
| 0.6.8 | Retained-in-place duplicate disposition | Integrate the existing without-`dups` simulation into the operator flow so a reviewed tree may remain in place with an honest simulated preservation disposition and an explicit statement that no storage was reclaimed. Do not silently change ordinary physical verification. | Released |
| 0.6.9 | Same-filesystem managed quarantine | Add dry-run-first, descriptor-relative, atomic no-replace movement of a reviewed duplicate tree to a retained quarantine on the same filesystem, with journal, undo, interruption, and fresh post-move verification boundaries. | Released |
| 0.7.0 | Cross-filesystem managed quarantine | Explicit capacity-checked retained copying, verified no-replace publication and strict recovery under ADR 0110. Originals remain in place; no cleanup or reclamation is implied. Existing rename never falls back to copying. | Released |
| 0.7.1 | Reviewable full migration plan and unattended-policy authoring | Build a complete target-local plan by composing every deterministic namespace transition without mutating media, derive the exact checkpoint evidence and decision bindings needed by unattended execution, expose the result for review, and require a separate explicit acceptance step before it becomes authority. Stop when any later-stage result cannot be derived safely. ADR 0112 implements retained-in-place, no-cache authoring; future managed-quarantine identities remain explicitly underivable. | Released |
| 0.7.2 | Queue manifest and planning | Define and validate a declarative local manifest binding each baseline, working collection, private state, quarantine destination, policy, and desired disposition; report a complete execution plan without running it. ADR 0114 implements strict zero-write declarations; media/capacity evidence remains an execution boundary. | Released |
| 0.7.3 | Sequential queue execution | Execute validated manifest entries sequentially by default, isolate every collection's state, and stop safely on the first unhandled outcome. ADR 0116 defines explicit apply and strict completion boundaries; ADR 0117 records release proof. | Released |
| 0.7.4 | Queue recovery | Resume individual collection jobs without rerunning completed work, define retry and skip policy, and preserve every fresh-evidence boundary. ADR 0118 defines explicit recovery, read retries and refusal of ambiguous partial mutations; ADR 0119 records release evidence. | Released |
| 0.7.5 | Queue synopsis | Aggregate stable per-collection outcomes into a path-private queue report without allowing one collection's success to mask another's failure or uncertainty. ADR 0120 defines historical reports. ADR 0121 records release evidence. | Released |
| 0.7.6 | [Read-only collection analysis](adrs/0122-collection-analysis.md) | Inventory arbitrary layouts and report mutually exclusive byte and exact-content extras, scope, time and incomplete evidence. Evaluate one collection at a time. ADR 0123 records release evidence. | Released |
| 0.7.7 | [Still-image coverage](adrs/0126-still-image-coverage.md) | Distinguish HEIC/HEIF, misleading names, supported JPEG variants and decoder limitations. Reconcile comparison coverage. [Release evidence](adrs/0127-v0.7.7-release-truth.md). | Released |
| 0.7.8 | [GIF playback](adrs/0128-gif-playback.md) | Validate and compare complete animations, test GIF name correction and preserve unsupported inputs. [Release evidence](adrs/0129-v0.7.8-release-truth.md). | Released |
| 0.7.9 | [Hosted CI reliability](adrs/0130-ci-efficiency.md) | Improve setup, share test fixtures and enforce cross-filesystem coverage. [Release evidence](adrs/0131-v0.7.9-release-truth.md). | Released |
| 0.7.10 | [Canonical extensions](adrs/0133-canonical-extensions.md) | Normalize mapped spellings and support verified JPEG and GIF corrections under protected names. [Release evidence](adrs/0134-v0.7.10-release-truth.md). | Released |

The [release map](#release-map) continues with performance in 0.8.x.

The sequence deliberately gives each patch one primary acceptance purpose. It
separates the operator loop from checkpoint consent, human output from a stable
report schema, saved context from unattended authority, logging from visibility
policy, logical duplicate disposition from physical movement, policy execution
from reviewed policy authoring, queue declaration from execution and recovery,
and measurement from concurrency. Each release requires its own implementation
evidence and independent review; planning status is not shipped behavior.

## Production readiness after the queue sequence

[ADR 0109](adrs/0109-migration-readiness-and-manual-retirement.md) makes the
completion of 0.7.0 through 0.7.5 the planned reassessment point, not automatic
production approval. The readiness checklist is in
[MIGRATION.md](MIGRATION.md#production-readiness-checklist).
Capacity must cover peak staged and retained data, and byte-distinct variants
need explicit review even when displayed pixels or playback match. Initial
copying/rescue and eventual operator cleanup remain separate from queueing.
Review readiness for the next collection independently. A whole-library
forecast and concurrency are optional.

Required engineering gates continue. Repeated operational pilots are not a
release ritual: use a targeted isolated working copy only for a specific
unresolved acceptance question, preserving its baseline and avoiding production
source access during ordinary development.

## Later promoted work

The post-v0.5.13 trials are complete enough to promote the version 0.6 and 0.7
sequence above. Collection names, paths, media, statistics, and identifying
metadata remain outside the repository. Targeted acceptance evidence may refine criteria under ADR 0109, but does not
silently change a planned release.

These have an accepted product direction. Some have planned slots in the
[release map](#release-map) and others remain unassigned.

- richer local collection statistics and historical comparisons;
- a collection-history command that summarizes committed runs and actions from
  the portable journal without exposing paths by default, including an explicit
  distinction between reversible operations and any future irreversible event;
- validation remediation guidance that turns findings into explicit next
  actions, including reversible quarantine planning for media that cannot be
  decoded, while never converting damage into an ignore rule or claiming an
  unsupported format is corrupt; reversible extension correction is sequenced
  separately under "Version 0.5 continuation" above;
- resumable rescue copying with capacity, case-collision, copy-completeness,
  destination, and final naming policy; this remains separate from the planned
  queue over already-declared baseline/working pairs and requires a larger
  mutation boundary;
- categorization of collection files beyond pictures and video, keeping tool-owned state and
  unrecognized files untouched, with the open design questions recorded in
  [RESEARCH.md](RESEARCH.md);
- a task-oriented root README readability and information-architecture sweep,
  including a table of contents, linkable status and command sections, less
  repetition, and links to detailed version, roadmap, and research records
  under `docs/`;
- metadata inspection/export with date provenance and confidence;
- report-only perceptual image/video similarity;
- explainable keeper-quality recommendations;
- reversible metadata or quarantine actions only after dedicated safety ADRs;
- broader POSIX portability beyond the tested Debian-family Linux, Red
  Hat-family Linux, macOS, and Linux-based WSL execution models, including safe
  atomic no-replace mutation primitives;
- dependency inventory, release SBOM, and outbound-network-denied tests;
- a local interface over the same command engine.

Optional local AI naming and semantic search remain in research until the
deterministic toolkit is mature and model origin, license, checksum, network
isolation, and suggestion-only behavior have an accepted design.
