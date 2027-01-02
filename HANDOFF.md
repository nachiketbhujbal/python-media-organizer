# python-media-organizer handoff

## Project scope

This repository is the complete durable source for the Python package. Future
work should rely on this handoff, the project instructions, source modules, and
tests; no earlier task or machine-specific path is required.

Private media-collections are never project fixtures and must never be moved
into this repository or named or described in source, tests, documentation,
logs, or Git history.

The primary product outcome is safe, local preservation when a media
collection is copied or rescued between storage locations and then reorganized,
renamed, validated, or deduplicated. The roadmap now treats directional
migration verification as delivered after the version 0.4 corruption-tolerant
evidence and shared-cache foundation. The promoted continuation prepares public
governance, corrects truthful extensions, simulates preservation without the
duplicate review tree, and coordinates one collection's production workflow.
Optional metadata enrichment, perceptual similarity, and local AI remain
secondary to proving that source content is accounted for.

Migration-verification reports must expose ignored and policy-excluded entry
points and define their verdict relative to the declared media-collection
scope. They must not silently turn system-managed or ignored trees into proven
absence, and they must not claim whole-device recovery.

## Current engineering direction

Version 0.8.1 is released and installed.
[ADR 0138](docs/adrs/0138-v0.8.1-release-truth.md) records 1,094 tests on
each platform and tagged distribution checks. Read the
[synthetic results](docs/RESEARCH.md#081-single-worker-measurements)
alongside the [benchmark guide](docs/BENCHMARKS.md). Single-worker hashing follows
[ADR 0137](docs/adrs/0137-streaming-video-sha256.md). Keep exact playback v2
digests and use the separate strict-decode key for video cache acceptance.
Older playback evidence cannot exclude partial decodes and is stale.
The next proposed step is bounded configurable workers in 0.8.2.

Version 0.7.10 implements [ADR 0133](docs/adrs/0133-canonical-extensions.md).
Canonical lowercase extensions are the default for verified mapped formats.
Use `correct-extensions --preserve-valid-extensions` or configure
`extension_correction.preserve_valid_extensions = true` to keep valid
spellings. Correction of HEIC/HEIF names requires JPEG or GIF signature
and matching complete decode. Verify exact directory spelling for case-only
changes, including recovery. Human summaries split the two operations.
Migration evidence keeps its existing combined file count.

Version 0.7.9 introduced the current CI checks.
[ADR 0131](docs/adrs/0131-v0.7.9-release-truth.md) records 1,012 passing
tests on each platform and the verified tag and distributions.
Hosted CI follows
[ADR 0130](docs/adrs/0130-ci-efficiency.md). Full jobs use a 20-minute
budget, report timing and require both cross-filesystem tests. See
[local test setup](README.md#tests) for the storage override.

Version 0.7.8 is released and installed under [ADR 0128](docs/adrs/0128-gif-playback.md).
[ADR 0129](docs/adrs/0129-v0.7.8-release-truth.md) records 1,001 passing
tests, the reviewed release and installation evidence.
`gif_content.py` checks the stream and loads every frame for validation,
extension correction and comparison. Use displayed-pixel v2 and validation
v4.

Version 0.7.7 introduced still-image coverage.
[ADR 0126](docs/adrs/0126-still-image-coverage.md) records the behavior.
[ADR 0127](docs/adrs/0127-v0.7.7-release-truth.md) records the verified release,
968 passing tests and the source archive membership check.
Validation distinguishes unsupported HEIF containers, damaged JPEGs and
mismatched names. It introduced v3 validation evidence. The finder
includes JPE and JFIF and reports exclusions separately from skips. HEIC and
HEIF names stay excluded from default duplicate selection. See ADR 0133
for the correction exception. See the
[release map](docs/ROADMAP.md#release-map) and
[ADR 0125](docs/adrs/0125-image-coverage-before-performance.md).

Version 0.8 starts with reproducible measurements. Compare optimized
per-frame SHA-256 and bounded parallel fingerprinting independently and
together under [ADR 0124](docs/adrs/0124-exact-video-performance-direction.md).
The [synthetic experiment](docs/RESEARCH.md#exact-video-fingerprinting-experiment)
does not establish a worker default. Preserve the sequential reference,
cache safety and fresh verification. Review readiness after 0.8.2.

ADR 0109 retains the promoted sequence through v0.7.5 and makes its completion
a production-readiness reassessment point. The migration runbook now names peak
capacity, byte versus media-content preservation, protected baselines, separate
initial copying, fresh final evidence, and operator-managed retirement as
explicit requirements. Required engineering gates remain; repeated routine
pilots do not. Targeted real acceptance uses disposable baseline copies and
must answer an unresolved question. Ordinary development needs no production
source access. No collection cleanup, baseline mutation, or release is implied
by this documentation change.

## Version 0.7.6 collection analysis

ADR 0122 adds independent analysis schema 1. The command in `analyze.py`
delegates to `analysis.py` and preserves the existing scan, mutation,
migration and queue interfaces. See `docs/ANALYSIS.md`. Reassess readiness
one collection at a time before any production work. ADR 0125 supersedes
the future scheduling slots in ADR 0122.

Version 0.7.6 was released and installed. ADR 0123 records the corrected
review target, 946 passing tests, protected merge, tag and package checks.
Pause for joint review before any live collection work. A whole-library
forecast and scheduling changes are optional.

## Version 0.7.5 release

ADR 0120 adds `queue report MANIFEST [--json]`. The CLI calls
`migration/queue_report.py` for the whole locked snapshot and both renderings.
`migration/queue_records.py` shares existing lock and private entry checks with
recovery. Reports reuse the schema 4 migration projection without media reads,
execution or state creation. Signed-off, unsigned, stopped, pending and
not-started rows remain distinct. See `docs/QUEUE_REPORT.md` for schema 1.

Independent review accepted `9675665f34d93bc23b4ffbc7bbb7327c37ce44e1`
after QUEUE-REPORT-R01 was corrected. The reviewer passed all 33 focused
tests. The owner passed 935 tests with no skips and 89 percent
coverage. PR #79 merged as `23493458985363d2e316e7c14d955ec8a17aff7f`.
The exact merge passed run `52869637945`. Tag `v0.7.5` points to that merge
and passed run `52870877351`. ADR 0121 records artifact and installation proof.
The installed command reported `pymo 0.7.5` at that release. The queue report
describes saved outcomes only. The subsequent review prioritized analysis.

## Version 0.7.4 release

ADR 0118 defines explicit `queue resume MANIFEST`, with zero-write recovery
preview and separate `--apply`. `migration/queue_recovery.py` validates the whole
queue and holds all existing private job locks before reading strict lifecycles
and typed outcomes. It preserves completed jobs, continues bound unfinished
jobs through the existing engine, and exclusively allocates unstarted jobs.
`--job N` selects one job without claiming whole-queue completion;
`--retry-job N` explicitly permits a failed read/preview retry. There is no
automatic failed-job skip or retry of a failed mutation.

Exhaustive private namespace inspection refuses incomplete initialization,
unreferenced child output and scratch artifacts. Each allocated child log is
synced with its parent before launch so an interrupted unrecorded child retains
a durable marker. Original directory/lock bindings and state/outcome snapshots
are rechecked throughout recovery. Unresolved journals stop recovery; occupied
managed destinations require committed journal/tree and approved-preview proof.
State/version/policy compatibility remains exact, so upgrading does not adopt
an older-version run. No persistent schema changes. Queue synopsis remains
v0.7.5. Independent Terra-medium review accepts corrected implementation
`bf96be78b11c6e1057b3cb8d303ee04aaec8d039` after RECOVERY-R01 and R02.
The complete owner gate passed 900 tests with two existing distinct-filesystem
skips at 88 percent subprocess-aware coverage. Ruff, Black, mypy, all-file hooks,
source/wheel inspection and installed synthetic interrupted two-job recovery
passed. The reviewer independently passed all 38 recovery tests. Final
documentation-only candidate `5e69048` also passed independent review.
PR #77 run `43639082570` passed all platform gates. Protected merge
`66d4736a140156e117879212c90b9ee60ab0c0df` passed exact-main run `43639823123`.
Immutable tag `v0.7.4` peels to that merge; tagged run `43640619871` and
local tagged source/wheel plus installed recovery checks passed. The installed
command reports `pymo 0.7.4`. ADR 0119 records exact artifacts and publication.
Version 0.7.5 subsequently added combined queue reports.
No real collection, retained evidence, protected work or workbook changed.

## Version 0.7.3 release

The maintainer lifted the post-v0.7.2 pause. ADR 0116 implements sequential queue
execution. `queue run MANIFEST` is a zero-write preview; `--apply` runs new
jobs using the exact bound policies through the existing unattended engine.
`migration/queue_run.py` owns exclusive private directory publication, per-job
initialization, sequential dispatch and strict completion checks. `queue_plan`
now retains a typed `BoundQueue` shared by planning and execution. The engine
accepts a boundary callback to recheck original queue bindings between stages.
`migration/private_io.py` propagates an ephemeral directory/lock constraint
through descriptor-relative stage state, logs and outcomes, including child
setup. It is not persisted authority and changes no on-disk schema.

Every started job retains separate state, logs and outcomes. Failure or
interruption stops the queue; existing state is never adopted. Queue recovery
and synopsis remain versions 0.7.4 and 0.7.5. Independent Terra-medium review
accepts implementation `c0409fd` after closing
four reproduced findings. The complete owner gate passed 862 tests with two
existing filesystem skips at 88 percent subprocess-aware coverage; static,
hook, build and isolated installed-package checks passed. Final candidate
`496ee47` passed independent review and PR #75 run `43543803058`. Protected
merge `c97380701c6b78424be516b14d3bfbe744304602` passed exact-main run
`43544525462`; immutable tag `v0.7.3` peels to that merge and passed release
run `43545313746`. The installed command reports `pymo 0.7.3`. ADR 0117 records
exact artifacts and installation proof. See `docs/QUEUE_EXECUTION.md`.
Queue recovery and reporting subsequently shipped in v0.7.4 and v0.7.5.
Real collections and the workbook remain untouched.

## Version 0.7.2 release

ADR 0114 adds read-only queue manifest planning. `queue.py` coordinates the CLI,
`migration/queue_manifest.py` owns strict private declarations and endpoint
observations, and `migration/queue_plan.py` validates cross-job separation and
complete policy bindings before projecting a deterministic path-private plan.
The existing policy parser is shared, and private policy artifact I/O now keeps
component-relative no-follow directory descriptors through leaf access to close
the independently reproduced QUEUE-R01 ancestry-substitution gap. The queue's
original parent binding also persists through nested receipt parsing and later
rechecks, addressing QUEUE-R02 without silently re-binding to a replacement.
No child runs or persistent state is created. Manifest and plan schemas are 1;
private policies remain schemas 4/5. Existing-state recovery is deliberately not
part of a new-job declaration. See `docs/QUEUE_PLANNING.md`.

A passing plan does not check media, capacity, authored namespace freshness or
future destination availability. These remain mandatory execution boundaries.
Independent Terra-medium review accepted implementation `dee1f44` after
QUEUE-R01 and QUEUE-R02 were resolved; 133 focused owner and reviewer tests
passed. The complete owner gate passed 830 tests with two existing filesystem
skips, at 88 percent subprocess-aware coverage. Final candidate `2c807f8`
passed independent review and PR #73 run `42391958578`. The protected
merge passed exact-main run `42392567482` and tagged run `42393170285`.
The immutable v0.7.2 tag peels to `481e16de0504c2cd09a365710d73ed8ec7100902`;
the command installed at that boundary reported `pymo 0.7.2`. ADR 0115 records
exact artifacts and installation proof. The maintainer requested a pause after this release,
before further evaluation or version 0.7.3 engineering; the maintainer later
lifted that pause. No production collection, baseline, workbook, cleanup or PyPI
operation occurred.

## Version 0.7.1 release

ADR 0112 implements target-local virtual planning with separate digest-bound
review and acceptance. `policy.py` coordinates private candidate schema 1;
`migration/policy_plan.py`, `plan_analysis.py`, and `virtual.py` compose the
existing deterministic transformation and exact-media policies over unchanged
source descriptors. `policy_files.py` owns exclusive private artifact I/O,
`policy_acceptance.py` binds separate create-once acceptance receipts, and
`policy_binding.py` adds fresh per-stage namespace checks to authored policy
schema 5. Existing schema-4 manually authored policies remain supported.

The authoring path is complete for retained-in-place, no-cache execution.
It refuses future managed-quarantine identities, existing working action
history, unsafe/ambiguous namespaces, and uninspectable media. It never writes
media or collection state during planning/acceptance, creates no scratch media,
and stops on unexpected execution evidence. Partially applied children still
require reviewed journal recovery; automatic queue recovery remains later work.
See `docs/POLICY_AUTHORING.md`. Independent Terra-medium review accepted
implementation `1bae676` after AUTH-R01 and AUTH-R02 were resolved. The
750-test owner gate passed with two ordinary-run filesystem skips. Final
candidate `213cc6b` passed independent review and PR #71 run `42341103475`.
Its protected merge passed exact-main run `42341600102` and tagged run
`42342058037`.
Version 0.7.1 is released and installed; its immutable tag peels to
`b81e5cbe8971d948ed0f789dca3e6f42d72a5f88`. ADR 0113 records exact artifact
and installation proof. Version 0.7.2 subsequently delivers queue manifest/planning. No
production collection, baseline or planner changed; no cleanup or PyPI
publication occurred.

## Version 0.7.0 release

ADR 0110 accepts explicit cross-filesystem retained copying. The new
`quarantine_copy.py` owns source evidence, staged copying, publication and
recovery; `quarantine_copy_record.py` owns strict journal bindings. Default
same-filesystem quarantine remains unchanged. Copy mode retains originals and
scratch, offers no destructive undo, and reports zero reclaimed space.
Coordinator state is schema 6, with outcome, policy, and report schemas 4.
Copy authority binds its exact source scope, destination, reserve and evidence.
Later execution/sign-off revalidates source and retained copy. JSON reporting
remains a read-only historical projection. See `docs/QUARANTINE_COPY.md` for
metadata limits and manual orphan review. Version 0.7.0 was released and
installed at that publication boundary.
Independent review accepted implementation `57e0fdf` and final candidate
`fe28e12` after COPY-R01 through COPY-R03 were resolved. The 697-test owner gate,
disposable actual-filesystem acceptance, PR #69 run `42334776314`, exact-main
run `42335212722`, and tagged run `42335973647` passed. Annotated tag `v0.7.0`
peels to protected merge `2af3cb4c32f5ef575dcddce4f4699176c65a2b0a`.
ADR 0111 records the exact artifact and installation evidence. Reviewed policy
authoring followed in version 0.7.1. No production collection or workbook changed.


## Product decisions

The package is named `python-media-organizer`, imports as `pymo`, exposes the
`pymo` command, and includes layered preservation through version 0.5.3,
validation truthfulness and cache compatibility through version 0.5.7, public
governance through version 0.5.8, reversible truthful-extension correction
through version 0.5.9, zero-write preservation simulation without destination
`dups` through version 0.5.10, guided single-collection migration through
version 0.5.11, and stable filesystem-identity verification roots through
version 0.5.12. Version 0.5.13 reconciles the authoritative documentation with
those verified releases and begins a privacy-preserving operational-evidence
phase without changing product behavior.
Version 0.6.0 adds a foreground `migrate --run` loop that advances routine
successful stages while retaining every existing operator checkpoint and
pausing after each successful validation for review.
Version 0.6.1 adds terminal-only `migrate --interactive` checkpoint questions,
with conservative defaults, one-question authorization, and private restart
records for accepted review and final sign-off.
Version 0.6.2 adds a concise path-private human synopsis projected from strict
private aggregate stage outcomes. It does not create preservation evidence,
stabilize a public report schema, or grant deletion authority.
Version 0.6.3 adds `migrate --resume PRIVATE_STATE_DIRECTORY` as an explicit
locator for an existing strict coordinator run. It recovers the recorded roots,
options, version, lifecycle, checkpoint, and outcome references without
searching for state or adding evidence, authorization, or a new checkpoint.
Version 0.6.4 adds explicit `migrate --json` over an existing coordinator run.
Stable report schema 1 and the human synopsis consume the same selected
aggregate projection. Report generation requires existing private state and
its lock, validates all referenced outcomes, rechecks the lifecycle, projection,
and collection identities, and emits only deterministic path-private JSON to
standard output. It creates no evidence or state and grants no workflow,
quarantine, deletion, or sign-off authority.
Version 0.6.5 adds explicit `migrate --unattended PRIVATE_POLICY_JSON` over the
same one-stage engine. Its original private schema-1 policy enumerates the exact reviewed
checkpoint evidence and planned-source content authorized for one bound run;
missing or changed authority stops before the decision. The mode retains the
human-managed absent-`dups` checkpoint and grants no deletion or quarantine
movement authority.
Versions 0.6.6 and 0.6.7 add independent logging thresholds and visibility
profiles without changing persistent-log opt-in or path-private defaults.
Version 0.6.8 adds retained-in-place duplicate disposition while preserving the
established external-quarantine alternative. It advances private restart state
to schema 4, private unattended policy to schema 2, and the path-private
migration report to schema 2. Pymo performs no move or deletion and reclaims no
storage on the retained path; final ordinary verification remains fresh.
Version 0.6.9 adds dry-run-first, reversible
same-filesystem managed quarantine for the complete reviewed `dups` tree. It binds a descriptor-pinned tree
manifest and explicit destination, uses one atomic no-replace directory rename,
appends strict action history, fully verifies the retained tree, and supports
exact-target undo plus interrupted-run recovery. The coordinator preserves
separate preview/apply authority and advances restart state, private outcomes,
unattended policy, and path-private reports to schemas 5, 3, 3, and 3. It never
copies, deletes, or claims physical storage reclamation for a same-filesystem
move. It is released under ADR 0106, with post-tag release truth recorded by
ADR 0107.
ADR 0105 makes version 0.6.9 the final version 0.6 release. ADR 0108 inserts
reviewed unattended-policy authoring at version 0.7.1: version 0.7.0 remains
cross-filesystem managed quarantine. Queue planning, execution, recovery
and reporting shipped through 0.7.5. ADR 0125 moves scheduling to 0.8.
Version 0.5.7 pluralizes the
architecture-decision directory as
`docs/adrs/` without changing runtime or package behavior. Version 0.5.8
selects Apache-2.0 and completes the controlled public transition with contained
CI, structured issues, private vulnerability reporting, and API-verified
no-bypass branch and immutable-release-tag rules. The repository is public
under the bootstrap protections; issue intake is enabled only after the 0.5.8
public-facing files land. Version 0.5.11 coordinates the manual production
runbook without automating rescue copying, quarantine, or deletion.
The package is a deliberately local-first tool for personal media collections.
Git tags are the authoritative version source; package code and `[project]` do
not contain a static version.

Version 0.4.0 makes directory traversal failures visible in scan reports and
places non-mutating validation first in every scan recommendation plan. Existing
validation behavior continues after known per-file decoder failures, and direct
regression coverage proves a damaged video does not prevent a healthy neighbor
from being checked. No health finding is converted into ignore configuration.

Version 0.4.1 adds a shared fail-closed filesystem discovery boundary.
Organization, renaming, and undo planning stop before mutation when recursive
enumeration is incomplete. The exact duplicate finders stop before creating
cache, duplicate directories, or action history when their owned flat media
directory cannot be listed completely. Organizer verification also refuses an
apparently complete verdict after a traversal failure. Report-only scan and
validation retain their distinct evidence-collection behavior.

Version 0.4.2 closes the remaining entry-level gap exposed by a read-only
damaged-filesystem acceptance check. Every enumerated name in a mutation,
undo, duplicate-analysis, or organizer-verification boundary now requires an
explicit no-follow metadata result; a name that returns `ENOENT`, another
metadata error, or a changed walk category stops the command before state is
created. Report-only scan and validation continue to count such names as
unreadable evidence and process readable neighbors.

Version 0.4.3 extracts cache filesystem coordination into a shared cache
service and introduces schema version 1. Generic derived evidence
is keyed by content SHA-256, evidence type, algorithm, and runtime. Stable file
observations retain an explicit analysis scope, relative path, device/inode,
size, modification/change times, and optional verified byte hash. Valid legacy
video caches remain read-only during lookup and migrate inside the private
staged database only when a subsequent fingerprint is successfully saved.
Migration uses an explicit SQLite savepoint, and schema validation rejects
non-standard JSON values and non-canonical observation paths.

Version 0.4.4 adds `pymo cache status COLLECTION [--cache PATH] [--json]`.
It inspects a
descriptor-pinned SQLite snapshot without creating a cache lock or any other
state, validates known exact-video payloads, reports aggregate algorithm and
observation freshness plus evidence coverage, and leaves runtime compatibility
to the consuming command. Missing and healthy caches return 0, invalid cache
health returns 1, and setup errors return 2. Human and schema-1 JSON reports do
not expose collection roots, cache paths, filenames, scopes, hashes,
algorithms, or runtime strings.

Version 0.4.5 adds `pymo cache warm videos COLLECTION [--cache PATH]`. It
fingerprints every safely discovered flat video instead of only duplicate
candidates, publishes each successful new exact-playback record immediately,
and performs no grouping or media mutation. An explicit cache path anchors the
database and sibling lock outside the analyzed collection so a read-only source
receives no derived state. The exact-video finder accepts the same external
cache path; it cannot be combined with `--no-cache`. Normal output is aggregate
and path-private;
`--show-files` explicitly reveals collection-relative failures. Incomplete
media coverage or unsafe cache state returns 1, invalid setup returns 2, and an
empty organized video directory returns 0 without creating cache state.

Version 0.4.6 activates whole-file SHA-256 observations in the shared cache.
An observation is reusable only for the same path-private collection root
identity, relative path, device, inode, size, modification time, and change
time. Video inspection publishes new hashes in configurable bounded atomic
batches and `--no-cache` disables both hash and fingerprint records. Before an
applied exact-video result may create any state, every reused hash involved is
read and verified again through a stable descriptor. Checksum scan may reuse
the same current observations from the local or an explicit external cache,
but remains strictly read-only and never persists its newly computed hashes.

Version 0.4.7 establishes `pymo.cache` as the cohesive package boundary for
disposable derived state before additional producers are added. A curated
facade exposes supported storage operations, while focused modules own the
schema/publication service, hash observation policy, read-only status,
deliberate warming, and nested CLI. The architecture review retains the
existing duplicate-media boundary, root command coordinators, shared safety
foundations, and authoritative action journal because those responsibilities
already have distinct lifecycles. Shared media classification moves out of the
organizer command into its own foundation module so cache, scan, validation,
rename, and duplicate code no longer depend on organizer ownership for that
policy. No CLI, schema, configuration, action-log, cache-path, or media behavior
changes.

Version 0.4.8 caches normalized ffprobe structure by content SHA-256, persisted
probe algorithm, and exact ffprobe runtime. Compatible payloads are decoded
through a strict typed schema before reuse; a runtime or algorithm change is a
cache miss, and malformed selected evidence stops safely. Newly computed hash
observations and probes from each bounded inspection batch publish together in
one locked atomic cache update. Output distinguishes compatible probe records,
actual reused probes, computed probes, and newly persisted records without
exposing paths. Cache status recognizes and validates probe evidence while
remaining runtime-agnostic and zero-write.

Version 0.4.9 adds the equivalent safe acceleration boundary for exact images.
Displayed-pixel fingerprints are keyed by complete-file SHA-256, persisted RGBA
normalization algorithm, and exact Pillow runtime. Hash observations and newly
decoded pixel evidence publish together in bounded atomic batches. The finder
supports its collection-local cache, an explicit external cache, or a complete
`--no-cache` opt-out. Before an apply may create state or move an image, every
reused byte hash involved is freshly descriptor-pinned and recomputed. Strict
payload validation also makes cache status recognize malformed or stale image
evidence without invoking Pillow. Shared writable-target policy and descriptor
hashing now live in the cache subsystem rather than video command ownership.

Version 0.4.10 generalizes deliberate cache warming to
`pymo cache warm {images,videos,all} COLLECTION`. Image inspection and cache
publication are separated from duplicate grouping, so every selector remains
strictly cache-only. Every selected layout and media set is preflighted before
the first write; combined warming also resolves required native video tools
before publishing image evidence. Empty selections create no cache or lock,
normal output remains aggregate and path-private, external caches remain
supported, and per-file failures retain resumable evidence while returning
incomplete coverage.

Version 0.4.11 records every freshly completed standard or full validation as
strict disposable evidence. The record links complete-file SHA-256 and exact
file observation to profile, semantic classification context, applicable
Pillow/ffprobe/FFmpeg versions, findings, outcome, and UTC completion time.
Content hash alone is deliberately insufficient because byte-identical files
with different extensions can produce different classification findings.
Normal validation never consumes old health as a substitute for a current
probe or decode. `--cache PATH` moves derived writes outside the collection;
`--no-cache` restores a zero-cache-read/write run. Validation JSON schema 2
reports fresh execution and cache-publication facts without paths.

Version 0.4.12 adds explicit `pymo validate --reuse-validation`. It reuses only
strictly compatible evidence with an exact file observation, content SHA-256,
profile, semantic context, validation algorithm, and applicable runtime. Every
candidate hit is reopened through the stable descriptor boundary before use;
changed or incompatible files fall back to fresh validation and publication.
Ordinary validation remains fresh, and fresh validation remains the required
mode for final migration sign-off.

Version 0.4.13 adds targeted `pymo cache refresh` operations for image
fingerprints, video fingerprints, standard validation, and full validation.
Image/video refresh bypasses persistent selected evidence and recomputes hashes
plus the applicable pixel, probe, and playback records. Validation refresh uses
the ordinary always-fresh descriptor-pinned path. Atomic selected-key upserts
preserve unrelated cache types, algorithms, runtimes, profiles, and collection
scopes. Refresh keeps the external-cache, privacy, bounded-publication,
organized-media ownership, and zero media/action-history mutation boundaries.

Version 0.5.0 adds report-only
`pymo verify-migration SOURCE DESTINATION`. It freshly hashes every in-scope
regular file in two distinct, non-nested trees through stable, no-follow,
collection-anchored descriptors and compares SHA-256-plus-length identities
independently of roots, paths, and filenames. Unique coverage is distinct from
duplicate multiplicity and destination-only content. Reports distinguish
complete in-scope coverage, definitely incomplete coverage, and unproven
filesystem evidence; schema-1 JSON and normal text remain root- and
filename-private unless relative path disclosure is explicit. Neither tree
receives cache, lock, configuration, action-history, duplicate-tree, or media
writes. Version 0.5.0 is exact-byte scope only; versions 0.5.1 through 0.5.3
subsequently add media equivalence and final layered sign-off.

Version 0.5.1 layers exact displayed-image evidence over source byte identities
that lack a destination byte representative. One representative per eligible
unique byte stream is freshly decoded through the same EXIF-transposed,
single-image RGBA dimensions-plus-pixels algorithm used by the exact-image
finder. Exact pixel coverage, missing pixels, and uninspectable source or
destination candidates are reported separately from byte coverage. Schema-2
JSON retains path privacy; relative image differences require `--show-files`.
The image layer does not claim metadata, encoding, container bytes, or original
file bytes survived, and it does not yet replace the byte verdict or exit
status. The shared normalization now lives in `src/pymo/image_content.py`
because duplicate and migration domains both consume it.

Version 0.5.2 adds the corresponding strict decoded-video layer for configured
video-extension source identities whose bytes are absent. It freshly probes one
representative per unique source and destination byte stream, then fully
fingerprints every supported source and only structurally relevant destination
stream through local FFmpeg. Supported remuxes can match under
`exact-playback-v2`; different frames, normalized timing, or decoded audio do
not. Schema-3 output keeps playback results separate from byte preservation and
does not claim source containers, metadata, codec bitstreams, or original bytes
survived. Native tools resolve only when video work is required, decoding is
sequential and timeout-bounded, and migration comparison never uses or writes
cache evidence. Shared probe/fingerprint primitives now live in
`src/pymo/video_content.py`; duplicate and migration policy remain separate.

Version 0.5.3 defines the final `layered-exact-preservation` contract. Each
unique source byte identity is accounted for by exact bytes, exact displayed
pixels, or strict decoded playback without hiding the lower-layer result. A
fresh second discovery validates every hashed file state, in-scope directory
namespace, unsafe entry category, and collection-root identity after media
decoding while refreshing non-blocking exclusion counts.
The final verdict is complete only when all declared source content is
accounted for and no unreadable, unstable, unsupported, or incomplete evidence
remains. Migration comparison still reads no cache and writes no state.
Completion is only eligible for human sign-off over stable namespace-visible
collection content; it neither proves whole-device recovery nor authorizes
automatic deletion.

Version 0.5.4 records multi-assistant repository coordination in ADR 0077 and
reconciles the overlapping research and roadmap planning records so each subject
has one home. `AGENTS.md` remains the only authoritative instruction file and a
tool-specific entry point is navigational rather than normative. An assistant
branch carries a `claude/` or `codex/` prefix that the merge commit preserves.
ADR numbers are reserved when a branch starts, claimed in its first commit, and
re-checked against the target branch before merge. Each release has one owner
and one reviewer: the owner writes the branch and its review-ledger resolutions,
while the reviewer reports findings through its own channel instead of
committing. Evidence and tests settle technical disputes, the maintainer is the
final product and policy tiebreaker, and unresolved dissent is recorded rather
than averaged away. Every subagent reads `AGENTS.md` and `HANDOFF.md`
completely. Runtime behavior, packaging, configuration, and tests are unchanged.

Version 0.5.5 makes a meaningful non-media content signature outrank a media
extension during validation discovery. A file positively identified as non-media
is no longer promoted to the kind its extension implies, is never probed or
decoded, and is reported as a warning-severity `extension_content_mismatch`
entry counted among other files rather than as a picture or video. An empty
stream is the absence of a signature rather than a non-media one, so an empty
media file is still validated and still an error; both spellings the signature
utility produces for an empty result are now packaged as generic types, because
descriptor-pinned callers read standard input. Where the utility is unavailable
the rule does not apply and the existing fallback warning stands. ADR 0078 is
the durable decision.

Version 0.5.6 reports a warning-severity `container_extension_mismatch` only
when the existing extensionless ffprobe result has an integer content-probe
score from 50 through 100, a non-empty demuxer family, and an explicitly mapped
packaged extension whose accepted family does not match. Shared families such
as MOV/MP4 and Matroska/WebM do not
false-positive; weak raw-stream probes, missing or malformed data, and custom
unmapped extensions make no accusation. Probe findings survive a later full
decode error. Standard and full validation evidence advance to version 2;
version-1 rows remain structurally valid but stale and non-reusable, so status
can report them and targeted refresh can publish version-2 rows while retaining
historical and unrelated evidence. ADR 0079 is the durable decision.

Version 0.5.7 moves the complete architecture-decision set from `docs/adr/` to
`docs/adrs/`, updates every tracked link and current path reference, and records
the documentation-layout decision in ADR 0080. It also ignores repository-local
`.pvt/` and `.worktrees/` state so private operational records and linked
worktrees cannot be added accidentally. Source, tests, configuration,
packaging, and command behavior are unchanged. The maintainer waived the
independent Claude review for this path-only release; `docs/CODE_REVIEW.md`
records the resulting follow-up debt.

Version 0.5.8 is the public-governance and contained-CI release. ADR 0081
selects Apache-2.0, keeps repository authority separate from recipients' source
rights, and records the risk-managed public bootstrap. The release adds the
root license and package metadata, privacy-conscious issue forms,
`SECURITY.md`, a fail-closed change classifier, one unconditional aggregate
gate, full Ubuntu/Fedora/macOS evidence for executable or workflow changes,
applicable checks on the exact `main` commit, and non-redundant tag artifact and
isolated-install proof. Documentation-only changes still run a lightweight
documentation/privacy gate, and manual dispatch always requests the full
platform set. Before Actions was enabled, the audited repository was made
public with issue intake closed; no-bypass `main` and immutable-tag rulesets,
read-only workflow tokens, immutable action references, a selected-action
allowlist, and approval for every external contributor were installed and read
back through the GitHub API. Issue intake and private vulnerability reporting
are activated and verified only after the versioned files reach `main`.

After rebasing onto released 0.5.7, the candidate passes Ruff, Black, mypy,
pre-commit, all 372 synthetic and real-FFmpeg tests with 88 percent
subprocess-aware coverage, the package build, exact Apache-license comparison,
and wheel/source license-metadata inspection. Hosted pull-request,
exact-`main`, tag, and installed-version evidence remain distinct release
proofs.

Version 0.5.9 adds `pymo correct-extensions COLLECTION` between
fresh validation and organization. It changes no media bytes and acts only on
fresh descriptor-pinned Pillow or confidence-gated extensionless ffprobe
evidence with immutable packaged canonical/synonym policy. It consumes no
validation cache. It is preview-first, protects `dups`, uses collision-safe
atomic no-replace renames under a distinct journal tool ID, rehashes applied
targets, and supports dependency-aware undo. Images must verify and fully
decode every frame. Exact packaged coverage protects TIFF-derived images and
camera raw extensions; video policy protects shared MOV/MP4/3GP,
Matroska/WebM, audio-capable ASF/Ogg/RealMedia, and raw MPEG elementary-stream
families. Weak probes, unsupported or corrupt inputs, meaningful non-media
content, and custom extensions remain untouched. Conclusive extensionless
media receive a canonical suffix. ADR 0082 is the durable decision. The first
local owner gate passed Ruff, Black, mypy, pre-commit, all 394 synthetic and
real-FFmpeg tests with 88 percent subprocess-aware coverage, the package build,
and an isolated wheel install. PR #41's initial three-platform hosted gate also
passed. Its independent Opus review found six policy/evidence issues, all
resolved and independently closed at exact head `7f34524`. The post-resolution
local gate passes pre-commit, all 409 tests at 88 percent coverage, and both
package builds; hosted run `33280352968` passes the classifier, Ubuntu,
Fedora 42, macOS, and aggregate quality gate at that same head. PR #41 merged
as `bee755a`; exact-main run `33281454347` and tag Release run `33281579793`
passed, annotated tag v0.5.9 resolves to that merge, and isolated installation
reports `pymo 0.5.9`.

Version 0.5.10 adds zero-write
`verify-migration --simulate-without-dups` under ADR 0083. It freshly hashes the
complete physical destination, inventories the fixed review tree separately,
and removes only its stable regular files from counterfactual byte,
displayed-pixel, decoded-playback, multiplicity, and destination-only evidence.
Unsafe or incomplete physical evidence remains fail-closed, final stability
revalidates the complete namespaces, and schema-5 output labels every verdict
simulated. Simulated completion is eligible only for human quarantine review;
ordinary fresh post-move verification remains required. The command does not
move, quarantine, delete, cache, lock, or action-log anything. The final owner
gate passes Ruff, Black, mypy, pre-commit, all 418 synthetic and real-FFmpeg
tests with 88 percent subprocess-aware coverage, source and wheel builds, and
isolated candidate installation. Opus independently reviewed the release,
reported SIM-R01 and SIM-R02, then closed both without further owner change at
exact head `9b0d39e`; hosted run `33284905006` passes Ubuntu, Fedora 42, macOS,
and the aggregate quality gate at that same head. Exact-main, tag, and installed
release proofs remain distinct release steps.

Version 0.5.11 adds `pymo migrate` over the documented production
sequence for one unchanged baseline and one working collection. With no log
directory it is zero-write and prints the complete plan. Explicit `--log-dir`
and `--start` bind private schema-1 restart state to the canonical roots,
installed pymo version, and common options. `--run-next` executes one child,
returns its real status, and never advances after failure. Previews and applies
remain separate, with a second coordinator `--apply`; only reviewed validation
status 1 has an explicit acknowledgement. The successful without-`dups`
simulation stops at a human external-quarantine checkpoint, whose confirmation
requires the working `dups` path to be absent before final fresh validation and
ordinary verification. The coordinator does not rescue-copy, automatically
quarantine, delete, or treat state as evidence. `docs/MIGRATION.md` remains the
operational authority; full copying and multi-collection queues remain later
research. ADR 0084 records the decision. Root and
log-directory separation now uses filesystem device-and-inode ancestry, so
case or Unicode aliases cannot make one physical directory serve both
collection roles or place private logs inside collection evidence. Coordinator
setup and unsafe-state failures return status 2, distinct from real child
status-1 findings. Independent review at candidate `51749dd` reported
GUIDE-R01 and GUIDE-R02; both are resolved and independently closed. The exact
post-review owner candidate at `5725a1b` passes Ruff, Black,
mypy, pre-commit, all 438 synthetic
and real-FFmpeg tests with 88 percent subprocess-aware coverage, source and
wheel builds, and isolated installed CLI proof at
`pymo 0.5.11.dev7+g5725a1b9b`. The installed-CLI acceptance path
performs real image extension correction, organization, deterministic renaming,
exact duplicate isolation, external quarantine, and final ordinary proof while
confirming the unchanged baseline and retained bytes. Independent review
closed GUIDE-R01 and GUIDE-R02 without further owner change. PR #43 merged as
`bf320a6`; exact-main and release CI passed, annotated tag v0.5.11 resolves to
that merge, all 438 tests passed at 88 percent coverage, and isolated-wheel
proof reported `pymo 0.5.11`.

Version 0.5.12 resolves MIG-R01 for direct standalone `verify-migration`.
Source and destination now use the same no-follow device-and-inode ancestry
boundary as the guided coordinator, so case, Unicode, or other aliases of one
physical directory and existing nested roots are rejected before evidence work.
Uncertain identity returns setup status 2, while genuinely distinct
case-sensitive roots remain valid. The report schema, path privacy, and
zero-write contract are unchanged. ADR 0085 records the shared migration-root
boundary. Exact owner candidate `27227e1` passed Ruff, Black, mypy, pre-commit,
all 441 synthetic and real-FFmpeg tests with 88 percent subprocess-aware
coverage, source and wheel builds, artifact/license inspection, and isolated
installed-CLI proof at `pymo 0.5.12.dev2+g27227e158`. Independent review
accepted that implementation head, and hosted run `34063366227` passed the
complete gate. The later release-ledger candidate `fe209f8` also passed hosted
run `34082891359`, but renewed exact-SHA review rejected it because source and
destination resolution still occurred outside the controlled identity-error
boundary. A self-referential root symbolic link could therefore return status
1 with a traceback and absolute-path disclosure. The owner correction catches
`OSError` and `RuntimeError` around both root resolutions and adds real
source/destination symbolic-link-cycle plus symmetric injected-error
regressions proving path-private setup status 2 and zero writes. Its complete
local gate passes Ruff, Black, mypy, pre-commit, all 447 synthetic and
real-FFmpeg tests with 88 percent subprocess-aware coverage, source and wheel
builds, artifact/license inspection, and isolated installed-CLI proof. Renewed
review then rejected exact head `18c6573` with MIG-R03 because the required-root
comparison did not retain endpoint identities through later observations,
GUIDE-R03 because guided migration path resolution escaped or followed private
state creation, and two release-truth contradictions. The owner correction now
uses strict existing-root ancestry with final endpoint revalidation, contains
all six guided command-line path roles before any optional private-state write,
and correctly described 0.5.12 as an unreleased candidate at that checkpoint.
The final owner candidate `be36189` passes Ruff, Black, mypy, pre-commit, all 473
synthetic and real-FFmpeg tests with 88 percent subprocess-aware coverage,
source and wheel builds, and artifact/license/privacy inspection. Independent
review accepted that exact head without findings, and PR #44's complete
Ubuntu, pinned Fedora 42, macOS, and quality gate passed. PR #44 merged without
head drift as `a6215de`; exact-main CI passed, annotated tag v0.5.12 resolves to
that merge, release CI built and installed the tagged artifacts, and both the
refreshed editable installation and a separate installed wheel reported
`pymo 0.5.12`.

Version 0.5.13 performs the authoritative post-release documentation
reconciliation under ADR 0086. It records versions 0.5.12 and 0.5.13 as
released, preserves the intermediate review history while closing its final
disposition, adopts the concise public product description, and establishes
controlled use of the released workflow on existing real collections as the
next evidence-gathering phase. Collection names, paths, media, statistics, and
identifying metadata remain outside the repository. Version 0.5.13 changes no
runtime, package, configuration, command, report, cache, journal, migration, or
media behavior.

[ADR 0087](docs/adrs/0087-operator-first-migration-roadmap.md) records the
operational conclusion from those privacy-preserving
trials: the preservation and transformation engine is ready for continued real
use, but the stage-by-stage operator experience is the dominant shortcoming.
Version 0.6 is therefore planned as small, independently accepted releases
covering the operator loop, interactive consent, human and machine reports,
resume and unattended policy, logging and visibility, and single-filesystem
duplicate disposition. ADR 0105 makes version 0.6.9 its endpoint, and ADR 0108
places reviewed unattended-policy authoring after cross-filesystem movement and
before sequential queue operation and storage-aware bounded scheduling in
version 0.7. The plan changes no current runtime behavior.
Private collection identities, paths, statistics, and detailed timing evidence
remain outside this public repository.

Version 0.3.19 aligns the roadmap's retained release ledger, the README's
next-work guidance, and the completed review record without changing runtime
behavior. Version 0.3.18 prefixes every physical line of normal human-readable
command logging with an ISO timestamp by default, retains `--timestamps` as an
explicit compatible spelling, and adds `--no-timestamps` as the console opt-out.
Structured JSON, help, version, and argument-parser output remain unprefixed,
while explicitly requested log files remain timestamped regardless of the
console choice. Version 0.3.17 adds `--summary` to both duplicate finders
for aggregate, path-private scans, applies, and undo previews without changing
dry-run, matching, cache, action-log, or verification semantics. Version 0.3.16
reports reusable fingerprint-cache records, fingerprints
required, and newly persisted records separately; `--no-cache` states its
complete no-read/no-write boundary without lookup or update claims. Version
0.3.15 adds independent, path-private monotonic durations for the
exact-video discovery, probing, fingerprinting, planning, apply, and
verification stages. Only stages that actually execute are reported, while the
CLI retains its whole-command runtime. Version 0.3.14 separates active-item
heartbeats from completed-work status and
withholds ETA projections until three items have completed. Heartbeats report
only the active item, completed count, and elapsed time, so a long decode never
repeats stale throughput or ETA. Version 0.3.13 replaces per-item forced
progress rows with at most ten stable
count milestones, genuinely due interval rows, and one final completed-work
row. Version 0.3.12 serializes cache access with a dedicated collection lock and
publishes fully synced, validated updates through atomic no-replace or verified
exchange operations without writing in place. Version 0.3.11 opens an existing
video fingerprint cache read-only through a
stable collection-anchored descriptor and fails closed if its pathname changes
or is unsafe. Version 0.3.10 pins Pillow image decoding to stable collection-anchored
descriptors. Version 0.3.9 records that GitHub Free cannot enforce branch
protection on this private repository and specifies the no-bypass `main`
ruleset to activate after a Pro upgrade or public transition. Version 0.3.8
pins video classification, hashing, ffprobe, and frame/audio fingerprinting to
stable collection-anchored descriptors. Version 0.3.7 limits automatic GitHub
Actions runs to pull requests targeting `main` and pushes to `main`, retains
deliberate manual dispatch, and caps each platform job at ten minutes while the
repository is private. Version 0.3.6 adds a pinned GitHub
Actions quality gate, adopts short-lived branches with CI-verified merge
boundaries, and streams descriptor-backed classification through portable
`file` standard input rather than asking the utility to classify `/dev/fd`.
The gate verifies Ubuntu, Fedora, and macOS representatives with the locked
release commands; WSL uses the supported Linux execution model, while native
Windows remains outside the current platform boundary. Version 0.3.5 makes scan
recommendations list every applicable action in safe
workflow order instead of suppressing rename advice when organization is also
needed. Version 0.3.4 separates evaluated research, promoted release plans, shipped
behavior, adversarial findings, and architecture decisions under the indexed
`docs/` tree, and establishes one primary purpose per patch release. Version
0.3.3 pins validation classification and decoder reads to stable,
no-follow file descriptors beneath the collection root, preventing concurrent
pathname swaps from redirecting reads. Version 0.3.2 separates validation
discovery, video stream policy, execution,
and report options into typed stages without changing behavior. Version 0.3.1
hardens validation path privacy, reports unreadable traversal,
minimizes native-tool output, validates basic video stream fields, and ensures
changing inputs are never mislabeled corrupt. Version 0.3.0 adds standard and
full-decode collection health reports with
path-private JSON, explicit relative-path opt-in, stable file-state checks, and
no media or collection-state writes. Version 0.2.6 separates command analysis,
planning, apply, and verification stages, consolidates shared duplicate policy,
and measures coverage across real CLI
subprocesses. Version 0.2.5 omits files detected changing during scan
classification or checksumming and guarantees final runtime/status reporting
for interruption.
Version 0.2.4 binds exact image/video conclusions to stable file state,
revalidates duplicate groups through apply, handles malformed media
conservatively, rejects invalid derived-cache data before decoding, and only
requires FFmpeg when at least two videos need comparison. Version 0.2.3 made
schema 1 journal parsing strictly fail closed and introduced descriptor-relative
atomic no-replace moves.

Hard requirements:

1. Mutating commands default to dry run and require `--apply`.
2. Never delete media, overwrite existing files, or silently choose a different
   undo destination.
3. Every applied filesystem operation participates in a collection-local,
   append-only `{collection-name}-actions-log.jsonl`.
4. Undo appends history. It does not erase the log or prior run records.
5. Preflight and identity checks abort safely when later changes make an older
   action impossible to reverse exactly.
6. All content processing stays local. There is no telemetry, cloud service,
   hosted AI, or automatic download behavior.
7. Persistent logs require an explicit `--log-file` path.
8. Python dependencies belong in `pyproject.toml`; uv owns the lockfile and
   development `.venv`.
9. Collection folders follow the four-character `pics`, `vids`, and `dups`
   convention.
10. Repository text and tests use generic synthetic collections only.
11. Shared packaged policy provides ignore, classification, renaming,
    image-inspection, and video-timeout defaults. Custom arrays may extend but
    not disable packaged lists.
12. Ignored path names remain private by default and under `--verbose`. Only
    explicit `--show-ignored` may list deterministic collection-relative paths.
13. Supported behavior is not removed in a patch release. The compatibility
    interfaces deprecated throughout v0.1 were removed at the v0.2 boundary.
14. `scan` never writes media, action history, or cache state, reports directory
    traversal failures, and recommends fresh validation before mutation.
    Exact-video previews may persist disposable fingerprints by default so
    later preview or apply runs resume; `--no-cache` disables both cache reads
    and writes.
15. Every durable decision has one numbered ADR. Ruff, Black, mypy, pre-commit,
    the complete pytest suite, and a package build are release gates.
16. File moves are descriptor-relative and atomically refuse occupied targets.
    A media collection must not span filesystems when files need to move.
17. Exact duplicate conclusions are valid only while the analyzed regular-file
    state is unchanged; retained originals stay checked through commit.
18. Invalid derived cache data stops early and is never automatically deleted
    or replaced.
19. Scan facts must come from stable file state; changed files are omitted and
    counted without revealing paths.
20. Ctrl-C returns status 130 and human-readable commands report their observed
    runtime even when interrupted or stopped unexpectedly.
21. Command entry points coordinate explicit, independently testable stages;
    image and video content definitions remain separate despite shared layout
    and collision utilities.
22. Release coverage includes child-process CLI execution and complements,
    rather than replaces, real integration and adversarial behavior tests.
23. Validation is media-non-mutating and independent of organized layout.
    Fresh validation evidence is disposable cache state; `--no-cache` restores
    the zero-state boundary. Repair or quarantine requires a future ADR and
    reversible mutation design.
24. Validation filenames are private unless `--show-files` is explicit; health
    errors return 1, warnings-only reports return 0, and setup errors return 2.

`{collection-name}-actions-log.jsonl` remains the authoritative portable
journal because it moves naturally with a media-collection on external storage.
SQLite is useful only as a derived, disposable collection-local cache or index.

## Current package layout

```text
python-media-organizer/
  pyproject.toml
  .pre-commit-config.yaml
  README.md
  AGENTS.md
  HANDOFF.md
  docs/
    README.md
    CHANGELOG.md
    CODE_REVIEW.md
    CONTRIBUTING.md
    MIGRATION.md
    RESEARCH.md
    ROADMAP.md
    adrs/
  src/pymo/
    __init__.py
    __main__.py
    cli.py
    classification.py
    collection.py
    config.py
    default_config.toml
    logging_config.py
    progress.py
    discovery.py
    file_safety.py
    extension_truth.py
    image_content.py
    cache/
      __init__.py
      cli.py
      hashes.py
      images.py
      paths.py
      probes.py
      service.py
      status.py
      validation.py
      warm.py
    migration/
      __init__.py
      coordinator_state.py
      coverage.py
      images.py
      inventory.py
      outcome.py
      report.py
      roots.py
      simulation.py
      synopsis.py
      verdict.py
      videos.py
      workflow.py
    action_log.py
    correct_extensions.py
    managed_quarantine.py
    migrate.py
    organize.py
    quarantine.py
    rename.py
    scan.py
    validate.py
    verify_migration.py
    video.py
    video_content.py
    duplicates/
      common.py
      images.py
      videos.py
  tests/
```

The CLI subcommands are:

```text
pymo organize COLLECTION
pymo rename COLLECTION
pymo scan COLLECTION
pymo cache status COLLECTION
pymo cache warm {images,videos,all} COLLECTION
pymo cache refresh {images,videos,validation-standard,validation-full} COLLECTION
pymo validate COLLECTION
pymo verify-migration SOURCE DESTINATION
pymo correct-extensions COLLECTION
pymo migrate BASELINE WORKING
pymo quarantine-dups COLLECTION DESTINATION
pymo find-image-duplicates COLLECTION
pymo find-video-duplicates COLLECTION
```

The six mutating tools support dry-run/apply behavior and `--undo`, which is
also a preview unless combined with `--apply`. `scan` and `cache status` are
strictly read-only. `validate` may write fresh disposable evidence unless
`--no-cache` is explicit; `cache warm` and `cache refresh` write only
disposable cache state. Neither changes media or action history. Global
`--verbose`, `--quiet`,
`--log-file PATH`, `--timestamps`, `--no-timestamps`, `--config PATH`, and
`--show-ignored` options go before the subcommand. `--show-ignored` and
command-specific options are also accepted by the selected command after its
collection argument. Configuration and ignored-path options are not applicable
to `cache status` or `quarantine-dups` and are rejected rather than silently
ignored.
`migrate` coordinates the existing commands through the restartable one-stage
engine. `--run-next` executes one child; version 0.6.0's `--run` may chain only
routine successful read and preview stages before pausing after a validation or
at the next operator checkpoint. It rejects the global single `--log-file`; its
explicit `--log-dir` owns private restart state and one child log per attempt
outside both collections.
Version 0.6.1's `--interactive` selector retains that one-child dispatch path
and asks in-process only at successful or status-one validation review, one
pending apply, duplicate disposition, and final sign-off. A saved managed
destination adds separate managed preview and apply questions. Only `y`
or `yes` accepts the current question; negative or empty input pauses except
that a pending status-one validation continues to return status 1, while
ambiguous, ended, or non-terminal input fails closed. Accepted review and
sign-off decisions are strict private restart attempts rather than evidence or
action history.

## Shared configuration and collection layout

`src/pymo/default_config.toml` is packaged read-only data, loaded for every
forward command. It contains the default ignore patterns, classification
extensions and MIME policies, rename noise tokens, image-inspection
extensions, video decode timeout, scan worker count, and progress interval.
Packaged-only correction maps name one canonical extension followed by accepted
synonyms for reviewed Pillow formats and unambiguous ffprobe families.
The boolean preservation setting controls spelling only. Exact
mapped-or-protected coverage prevents a newly classified extension or video
family from silently gaining mutation authority.
Collection
or explicit custom arrays
extend packaged arrays; they cannot remove safety defaults. A custom video
timeout overrides the packaged value, while `--decode-timeout` has final
command-line precedence.

`src/pymo/config.py` validates schema version 1 into frozen, typed policy
objects. Its immutable validation container-family map is packaged-only and
must exactly cover the packaged video extensions; a collection cannot redefine
it, and a custom added video extension receives no container accusation. A
separate immutable extension-correction map cannot be redefined by a collection,
so a custom classification extension receives no rename authority. A
collection-root `.pymo.toml` extends the supported packaged policy automatically.
`--config PATH` selects a different custom extension file for that command.
Ignore patterns match case-insensitive basenames or collection-relative paths,
and an ignored directory protects all descendants.

`src/pymo/collection.py` owns the invariant paths for `pics`, `vids`, `dups`,
the optional config, disposable shared derived cache and lock, and collection-named
action log. These names are intentionally not configurable because cross-tool
ownership, portable undo, and compatibility require one interpretation.

Ignored paths are excluded from moving, renaming, media classification,
fingerprinting, deletion, and action history. Symbolic links remain a separate
safety condition and are never made acceptable by an ignore rule. The
organizer may leave a source directory that still contains ignored metadata;
verification treats such a metadata-only tree as intentionally preserved.
Malformed, unknown, absolute, or parent-traversing configuration stops before
mutation. Undo remains action-driven and does not reinterpret historical
operations through current ignore settings.

All forward commands report the number of ignored entry points without naming
them. `--verbose` does not relax that privacy default. Explicit
`--show-ignored` adds a sorted collection-relative list without printing the
absolute collection root. If the user also requests `--log-file`, those listed
paths are deliberately included in that log.

Assigned module constants are reserved for explicit on-disk compatibility
boundaries such as schema, report, and fingerprint algorithm versions, with an
adjacent justification. Dispatch, logging, collection paths, tool identifiers,
operation identifiers, timestamp patterns, and policy collections do not use
scattered mutable globals.

## Shared action log

`src/pymo/action_log.py` stores one `{collection-name}-actions-log.jsonl` in
each media-collection.

- Paths are relative to the collection, preserving portability.
- Runs and actions have UUIDs.
- File actions record size, SHA-256, device, and inode identity.
- Every mutation is preceded by a flushed and synced `ACTION_PLANNED`, then an
  `ACTION_COMPLETED`; successful runs end with `RUN_COMMITTED`.
- The journal is locked during mutation recording.
- Undo plans are fully checked before changes begin.
- Later active runs sharing file identities or paths block earlier undo.
- Interrupted applies can be discovered and reversed from logged plus observed
  state.
- Successful undo writes new events and retains the complete audit trail.

This ordering is intentional. For example, if organization is followed by
renaming, organization cannot be undone until renaming is undone. The same rule
applies when a duplicate finder later moves a renamed file.

The promoted future direction includes a path-private collection-history
synopsis over this journal and a separate duplicate-finalization command. Any
irreversible disposal must remain outside the duplicate finders, require fresh
preservation evidence and explicit confirmation, and be recorded as an
irreversible audit event without pretending it can be undone. Its journal
schema and quarantine/deletion ceremony are not yet designed or implemented.
Normal verification continues to include `dups` because it reports the real
target namespace. Version 0.5.10 adds the explicit zero-write
`--simulate-without-dups` mode that inventories that tree but prevents it from
satisfying coverage and clearly reports a simulated post-finalization verdict.

Version 0.5.9 promotes reversible extension correction, and version 0.5.11
promotes guided orchestration over explicit baseline and working-copy state.
Actionable damaged-media guidance and quarantine remain later work.
Multi-collection queue planning, sequential execution, explicit recovery and
aggregate reporting shipped through version 0.7.5. Measured scheduling remains
a separate roadmap unit. Version 0.9 plans a verified transfer into an empty
destination with its own capacity, collision, recovery and evidence policies.
Permanent cleanup remains outside the plan. Existing organizer collisions are
already resolved to Finder-style numbered names
during planning and still protected by atomic no-replace moves during apply.

Version 0.2.0 removed CSV organizer undo and `--manifest`, grouped image-output
migration and its options, the image finder's no-op `--recursive` option, and
fixed-name `media_actions.jsonl` detection. Users needing one of those v0.1
interfaces must use version 0.1.5 to finish the migration or undo before
upgrading. New work uses collection-named JSONL and creates none of the removed
CSV or grouped artifacts.

Do not treat current action-log schema version 1, persisted tool/action IDs, or
the human-readable “Group” report label as legacy. Current logs depend on those
identifiers, and report grouping does not create `group_*` directories.

## Organizer

`src/pymo/organize.py` recursively flattens a supplied collection into:

```text
media-collection/
  pics/       pictures directly inside
  vids/       videos directly inside
  other files directly at the root
```

It uses the operating-system `file` utility for content-aware MIME detection
where useful, with extension fallback for generic/unknown results. It fixes
media already in the wrong destination, uses collision names such as
`name (1).ext`, skips symbolic links, removes only directories that became
empty, and performs post-apply verification.

The whole `dups` tree is protected so isolated copies are never pulled back
into normal media folders. If an applied run created `pics`, `vids`, or removed
empty source directories, logged undo restores the exact recorded structure.

## Renamer

`src/pymo/rename.py` creates deterministic names without pretending to see the
content. The format combines a normalized collection name, `image` or `video`,
a stable sequence, a trustworthy timestamp/date or `undated`, and cleaned
descriptive tokens where the original name contains useful words.

It recognizes selected EXIF and filename date patterns, distinguishes date-only
evidence from complete timestamps, removes opaque hashes/platform noise and
repeated collection text, leaves non-media and canonical names unchanged, and
protects `dups`. Applied renames are verified and logged as `RENAME` actions.

Local visual-language naming is accepted only as an optional future feature:
models must be explicitly installed, verified, licensed, local-only, and unable
to fall back to a network service. Suggested names must be reviewable rather
than applied automatically.

## Exact image duplicates

`src/pymo/duplicates/images.py` owns only `pics` and `dups/pics`. It does not
require, inspect, create, validate, or modify `vids` or `dups/vids`.

It uses Pillow to apply EXIF orientation, convert to RGBA, and SHA-256 hash
dimensions plus decoded displayed pixels. Filenames and metadata do not affect
still-image equivalence. Supported GIF animations additionally bind playback
controls and every rendered frame. Other multi-frame, unreadable and unsafe
inputs are skipped.
Every candidate is opened through a no-follow descriptor relative to the
collection root. Pillow receives a non-owning binary stream over that pinned
descriptor, and both the descriptor and pathname are revalidated after pixel
decoding. A concurrent pathname or parent-directory swap therefore cannot
redirect Pillow to unrelated local content.

Whole-file observations and displayed-pixel fingerprints use the shared cache
by default. Reuse requires matching content SHA-256, normalization algorithm,
and exact Pillow runtime. The finder accepts an external writable cache or
`--no-cache`; a reused hash participating in apply is recomputed before any
review directory, action history, or move is created.

Within an exact group it keeps the largest file, then oldest on a size tie,
then stable filename order. Extra copies move to flat readable names such as
`retained_copy(1).jpg`. The report distinguishes scanned bytes, retained
original bytes, duplicate bytes, and potentially reclaimable storage. Nothing
is deleted.

The matching, keeper policy, readable names, conservative skips, action-log
integration, and undo behavior are approved. Do not change these core choices
without an explicit user request.

Both duplicate finders accept command-specific `--summary`. It preserves
aggregate progress, counts, storage, cache/timing facts, final outcomes,
dry-run guidance, and verification status while suppressing collection paths,
filenames, run IDs, group/action listings, per-video start rows, and per-file
skip details. The same boundary applies to undo previews and applies. It cannot
be combined with `--show-ignored`, which explicitly requests path output.

## Exact video duplicates

`src/pymo/duplicates/videos.py` is implemented and owns only `vids` and
`dups/vids`. It does not require, inspect, create, validate, or modify `pics` or
`dups/pics`.

FFmpeg and ffprobe are explicit native executables. The implementation:

1. Discovers flat videos with the same conservative classifier used by the
   collection tools.
2. Computes whole-file SHA-256 as a cheap exact-byte identity and cache key, or
   reuses it only for an exact current file observation.
3. Uses ffprobe JSON for structure, dimensions, timing, orientation, audio, and
   candidate bucketing, reusing only content/algorithm/runtime-compatible
   normalized probe evidence.
4. Streams FFmpeg `framehash` output with microsecond-normalized frame timing
   and autorotated displayed frames.
5. Streams normalized decoded PCM into SHA-256 and includes audio start timing.
6. Combines structure, frame/timing, orientation, and audio facts into the
   `exact-playback-v2` fingerprint.

The explicit `-enc_time_base:v filter` setting is important. A generated timing
regression test caught a previous normalization error; algorithm version `v2`
prevents reuse of stale fingerprints from that behavior.

A strict match can span byte-different remuxed containers but requires exact
supported decoded playback. Different audio or playback timing does not match.
Recompression, cropping, shortening, watermarking, and merely perceptual
similarity do not enter the automatic move path.

Unsupported or ambiguous cases are reported and retained: corrupt inputs,
multiple video/audio tracks, attachments, subtitle/data streams, and HDR or
high-bit-depth video. Decoding is bounded and streamed; decoded temporary media
is never created.

Every inspected video carries a stable device/inode/size/time snapshot.
Classification, whole-file hashing, ffprobe, and both FFmpeg decode passes use
one no-follow descriptor opened relative to the collection root; native tools
receive an inherited `/dev/fd` input. The finder rechecks the descriptor and
pathname before grouping and during applied moves. Both exact-media finders
reject a changed file or stop an apply rather than reuse a stale exact-match
conclusion. A hash reused from disposable cache state is freshly recomputed
before an apply creates the review tree, action history, or a move.

FFmpeg input protocols are restricted to `file,pipe`, and tests assert that
decode commands contain no macOS, Windows, or X11 capture input. The tool does
not need Screen & System Audio Recording, Camera, or Microphone permission.

Preview and applied runs use collection-root `.pymo.sqlite3`. It is a derived
cache keyed by exact file observations plus content SHA-256, evidence algorithm
version, and the relevant native runtime. Fingerprints are persisted
immediately; new whole-file hashes and normalized ffprobe evidence are persisted
together in bounded batches controlled by
`performance.cache_publication_batch_size` (default 32). An interrupted preview
retains completed publications and a later `--apply` reuses them. The command
reports reusable and required hashes, actual probe reuse and computation,
candidate-relevant reusable fingerprints, and how many new records were durably
persisted. `--no-cache`
disables all cache reads and writes and emits no lookup or update claim.
`--cache PATH` instead selects an external database and sibling lock; the two
options are mutually exclusive.
Existing cache schemas and rows are validated read-only before decoding. The
read-only SQLite connection uses a stable no-follow descriptor anchored beneath
the collection root, and a pathname swap stops safely rather than redirecting
the read. An invalid cache is preserved and reported; moving it aside or
explicitly using `--no-cache` is the recovery path. FFmpeg is resolved only when
discovery finds at least two eligible videos.

Schema version 1 is shared rather than video-specific. It contains exact
schema metadata, generic derived evidence, and file-identity observations.
Validation evidence uses this generic schema with profile-specific algorithms,
canonical semantic-context/runtime namespaces, strict path-private payloads,
and exact observations; no schema migration is required.
Existing valid legacy `video_fingerprints` databases are still read without a
write; the next successful cache update migrates their rows in memory and
publishes the complete versioned database atomically. The low-level service
anchors safety to the cache directory rather than the analyzed media root, and
both exact-video warming and duplicate analysis can therefore use an explicitly
separate writable cache for a read-only source.

Cache readers share collection-root `.pymo.sqlite3.lock`; writers acquire it
exclusively and re-read the latest public database before merging a completed
update. Concurrent first writers use an exclusive create-or-open sequence and
serialize on the same verified lock. Updates are built in memory, serialized to a random private
`.pymo.sqlite3.new.*` descriptor, synced, reopened read-only, and fully
validated. A missing public cache is published with an atomic no-replace rename;
an existing cache uses an atomic exchange whose displaced identity is verified
before the prior derived database is removed. The collection directory is
synced after publication. SQLite never writes through the public pathname, and
successful runs leave no journal, WAL, shared-memory, or staging sidecars.
Interruption before publication leaves the prior cache intact and may leave an
ignored staging database for inspection; pymo does not silently remove it.

The finder mirrors image behavior for deterministic keeper choice, readable
`copy(n)` destinations, no overwrite/delete, action-log undo, post-operation
verification, and retained/duplicate/reclaimable storage reporting.

Full FFmpeg fingerprint decoding remains sequential. FFmpeg already performs
internal threading, and parallel decode processes can contend for disk and CPU,
especially on external media. Add bounded process-level decoding only after
representative benchmarks demonstrate a reliable benefit.

The finder reports required candidate-fingerprint count and bytes before
decoding, an observed aggregate rate after completed candidates, and an ETA
after at least three completed observations. A configurable heartbeat while a
single FFmpeg
subprocess remains active reports only active item, completed count, and
elapsed time; it never repeats stale rate or ETA data. Completed-work
status uses ten evenly spaced count milestones, interval-due rows, and one final
row rather than forcing output for every candidate. These reports do not include
filenames. The default interval is 15 seconds through
`performance.progress_interval_seconds`; accepted values are 1..3600.

The exact-video pipeline reports independent `Stage timing` records for
discovery, probing, fingerprinting, and planning. Applied runs also report
apply and verification when duplicate moves actually execute. These monotonic
records contain a fixed stage label and duration only; they do not disclose a
collection path or filename and do not replace the final command runtime.

## Derived cache status

`pymo cache status COLLECTION` inspects the default collection-local
`.pymo.sqlite3` without creating `.pymo.sqlite3.lock` or any other state.
`--cache PATH` selects an external cache for this inspection only; it does not
authorize another command to write there. Human and schema-1 JSON reports are
path-private and aggregate cache format/storage, evidence types and namespaces,
algorithm compatibility, file-observation freshness, evidence linkage, and
pending legacy migration.

Status opens the cache directory and public database through no-follow
descriptors in SQLite read-only mode, validates the exact generic or legacy
schema plus every known exact-video payload, and rechecks the cache and
directory identities afterward. Observation scope must match the current
collection root identity; another collection's record is stale even when its
relative path happens to match. A concurrent atomic replacement invalidates
the snapshot. Observation freshness walks collection-relative parents through
no-follow descriptors and never reads media content. Runtime compatibility is
not checked because status does not invoke FFmpeg; the exact-video command
remains authoritative for actual reuse.

A missing cache is healthy operational state and returns 0. Valid current and
legacy caches also return 0, with legacy migration reported as pending. Unsafe,
unreadable, corrupt, malformed, or incompatible caches return 1 without being
changed. Invalid collection setup returns 2. Dispatched help and parser errors
remain plain and do not receive the normal timestamped runtime footer.

## Derived cache warming

`pymo cache warm {images,videos,all} COLLECTION` deliberately populates one or
both supported evidence families. Images use the exact-image descriptor-pinned
hash and displayed-pixel inspection path over `pics`; videos use the hash,
probe, and decode path over `vids`. Inspection is separate from duplicate
grouping. Selected layouts, discovery, and any required native tool setup
complete before the first cache write. Bounded atomic publication keeps
successful evidence resumable without planning duplicates, creating `dups`,
moving media, or appending action history.

The default cache remains collection-local. `--cache PATH` selects an existing
external parent directory and anchors both the database and sibling lock there,
allowing a read-only collection to remain unchanged. Normal output does not
name paths; `--show-files` deliberately lists collection-relative failures.
Any unrepresented discovered media produces exit 1 while preserving completed
evidence. An empty selected media set returns 0 without creating state; empty
video input does not resolve FFmpeg. Image-only and video-only warming require
only their owned organized folder, while `all` requires both. The command does
not replace collection scan, validation, or preservation verification.

## Targeted cache refresh

`pymo cache refresh {images,videos,validation-standard,validation-full}
COLLECTION` forces one named evidence family to be recomputed. Image refresh
re-hashes and re-decodes displayed pixels in `pics`; video refresh re-hashes,
re-probes, and re-decodes playback in `vids`. Byte-identical content may share
one derived computation inside the current run, but persistent selected
evidence is never accepted as a hit. Validation targets run the fresh standard
or full profile over any layout and publish their current results.

Refresh performs atomic upserts and never deletes the cache, so unrelated
records survive. It supports the same external writable-cache, path-private
failure reporting, configuration, and ignored-path rules as its underlying
operation. It never creates `dups`, moves media, or appends action history.
Invalid structural cache state fails closed; refresh is deliberate
recomputation, not automatic repair or a preservation verdict.

## Collection scan

`src/pymo/scan.py` provides the read-only first-run `pymo scan COLLECTION`
report. Its fast profile inventories files, storage, extensions and detected
content types; reports layout and canonical-name readiness; summarizes review
storage and same-size duplicate potential; estimates checksum and exact-video
work; reports existing local pymo state; and recommends next commands.

`--checksums` hashes only same-size picture and video candidates and reports
exact-byte copies. It does not substitute for displayed-pixel image or decoded-
playback video matching. Current whole-file observations may be read from the
collection cache or `--cache PATH`; aggregate output distinguishes reuse from
new computation. Scan never creates a cache or lock and never persists its
computed hashes. `--json` emits stable schema version 1 without the
collection name, root path, or filenames. Relative ignored paths remain opt-in
through `--show-ignored`.

The scan does not create an action log, cache, or other collection state.
Content classification uses a bounded thread pool, defaults to four workers,
is configurable through `performance.scan_workers`, and can be overridden with
`--workers 1..32`. Checksumming is deliberately opt-in; FFmpeg decoding is not
part of scan.

File state is captured at discovery and checked around classification and
checksumming. Detected changes are omitted from inventory and duplicate facts
and reported as an aggregate `changed_entries` count without revealing paths.
Directory traversal failures are counted and warned about instead of silently
omitted. Recommendations begin with fresh, non-mutating validation, then
truthful-extension correction when media is present, before organization,
renaming, or duplicate isolation.

## Directional migration verification

`src/pymo/verify_migration.py` coordinates report-only
`pymo verify-migration SOURCE DESTINATION`. The `src/pymo/migration/`
subpackage owns fresh stable inventory, layered byte/image coverage and
multiplicity accounting, counterfactual review-tree partitioning, final
preservation policy, and the root-free schema-5 report. The command never
writes cache, locks, configuration, action history, duplicate trees, or media
to either collection.

Version 0.5.0 identifies each in-scope regular-file stream by complete SHA-256
plus length. Paths, filenames, root names, and aggregate sizes are not content
identity. One destination representative may cover several byte-identical
source copies; duplicate reduction and destination-only content are reported
separately. Both trees are freshly read through collection-anchored no-follow
descriptors rather than relying on cached historical hashes.

The verdict is `complete` only for the declared in-scope byte contract,
`incomplete` when complete evidence proves source identities absent, and
`unproven` when source evidence is incomplete or destination failures could
hide a missing representative. Symbolic links are never followed. Ignored
entry points and pymo-owned state are counted but outside the byte scope; the
stricter post-transformation sign-off boundary is implemented by version 0.5.3.
Normal output reveals no roots or filenames. `--show-files` and
`--show-ignored` deliberately expose collection-relative details.

Version 0.5.1 adds the separate exact displayed-image layer for byte-missing
source identities with configured exact-image extensions. It freshly decodes
one representative per unique source and destination byte identity using
EXIF-transposed single-image RGBA dimensions plus pixels. A metadata-varied or
losslessly re-encoded image can therefore be content-represented while its
absent source bytes remain visible. Source decode failures make that layer
unproven; destination decode failures make an otherwise missing match
unproven. Schema 2 reports the layer independently and keeps command status
tied to the byte verdict until version 0.5.3 defines combined sign-off.

Version 0.5.2 adds strict decoded-video evidence for byte-missing configured
video-extension identities. It freshly normalizes supported structure through
ffprobe and streams complete displayed frames, timing, and decoded audio through
FFmpeg under `exact-playback-v2`. Structurally incompatible destination streams
are not fully decoded because they cannot match. Source inspection failures, or
relevant destination failures that could hide a match, make the video layer
unproven. Schema 3 reports exact playback independently and keeps command status
tied to the byte verdict until the version 0.5.3 final-sign-off policy.

Version 0.5.3 combines those fresh layers in schema 4, re-discovers both trees
after all media work, and bases command status on the final preservation
verdict. Exact bytes, pixels, and playback remain separately visible; missing
unknown content is incomplete, while unsupported recognized media or uncertain
filesystem evidence is unproven.

Version 0.5.10 adds the explicit
`--simulate-without-dups` mode. It hashes the physical destination once, reports
the fixed review tree separately, and prevents its regular files from entering
any simulated destination evidence layer. Physical review-tree problems still
block completion, the full physical destination is revalidated, and every
schema-5 layer and final verdict is marked simulated. Ordinary verification
continues to include `dups` and is required after retained external quarantine.

The focused independent review at candidate `98183af` reproduced all 417 tests
and accepted the overall contract, then found that lexical path equality could
miss a differently cased stored review-directory name on a case-insensitive
filesystem. The release resolves the canonical directory to its discovered
spelling by no-follow device and inode identity, retains the case-sensitive,
regular-file, and symbolic-link boundaries, and adds a filesystem-aware
cross-platform regression. The same review's exit-status documentation gap is
resolved by distinguishing simulated status 0 quarantine-review eligibility
from an ordinary observed result eligible for final sign-off.

## Guided single-collection migration

`src/pymo/migrate.py` coordinates `pymo migrate BASELINE WORKING` while
`migration/workflow.py` owns the fixed ordered stages and child arguments and
`migration/coordinator_state.py` owns private schema-6 restart state. The
command with no `--log-dir` prints a zero-write plan. `--start` creates one
explicit external private directory, binds canonical roots, exact pymo version,
and common options, and publishes mode-0600 state atomically under a dedicated
lock. State is strictly parsed as an ordered lifecycle and is neither cache,
action history, migration evidence, nor an external tracker.

The coordinator proves baseline, working, and private-log separation through
device-and-inode ancestry rather than lexical spelling, including when the log
directory leaf does not exist yet. This rejects aliases on case-insensitive or
normalizing filesystems without rejecting genuinely distinct case-sensitive
directories. Coordinator setup, state, and invocation errors return status 2;
executed children retain their actual statuses.

`--run-next` invokes the installed child CLI through the same interpreter and
executes at most one checkpoint. Version 0.6.0 adds `--run`, which invokes that
same path repeatedly only while routine evidence or preview children succeed. It
reloads the strict persisted lifecycle, requires exactly one new successful
attempt for the dispatched child, retains its initial roots, version, options,
and creation binding, and revalidates both collection directory identities
between children. Every successful validation pauses for review because
warning-only findings return status 0. A failure is recorded, returned with
its exact status, and stops the loop. Validation status 1 alone can advance
after separate `--accept-status`; other statuses must be resolved and rerun.
Each mutating preview precedes a distinct apply stage that stops `--run` and
still requires `--run-next --apply`. Ordinary fresh verification follows every
applied transformation. Common options are forwarded only to child commands
that own them, and each attempt receives a unique private log.

Version 0.6.2 adds a private aggregate outcome beside each coordinator child
log and records its filename plus observed duration in restart state. The child
command owns its typed facts; the coordinator validates the outcome against the
stage command, result kind, exit status, schema, and values before advancing.
Every resume preflights the complete required outcome history before another
child can run. Outcome reads and exclusive creation pin the private parent
directory and operate on the leaf by descriptor, refusing parent or leaf
substitution.
Current status and automatic or interactive boundaries project those owned
facts into a concise human synopsis. It distinguishes previewed from isolated
duplicates, potential recovery from proven reclamation, simulated from observed
preservation, and pending or stopped state from completed sign-off. Paths and
filenames remain private. These private records are bookkeeping, not a stable
interchange format, fresh evidence, action history, quarantine proof, or
deletion authority. ADR 0091 records the boundary.

Version 0.6.3 adds `--resume PRIVATE_STATE_DIRECTORY` as an alternative locator
for every existing continuation action. The named directory must already
contain strict private state. The coordinator recovers its canonical roots and
common options, requires the exact installed pymo version, revalidates root/log
separation and all required outcomes, and then uses the same status,
one-child, safe-loop, interactive, acknowledgement, quarantine, or reviewed
apply path. It never auto-discovers state, accepts conflicting overrides, or
turns restart bookkeeping into evidence or authority. The original positional
roots plus `--log-dir` form remains supported. ADR 0093 records the decision;
it does not change the report or workflow authority boundaries.

Version 0.6.4 adds `--json` as a mutually exclusive report-only action. It
accepts either the explicit resume locator or the original three-path locator,
requires the existing state file and state lock, and validates every required
private outcome before projecting schema 1. The coordinator reloads the exact
state, rechecks both collection identities, and rebuilds the same report before
emission so a lifecycle, collection, or outcome change cannot silently cross
the output boundary. The CLI suppresses timestamps, debug messages, progress,
and the final runtime line for the JSON surface. Selected aggregates omit roots,
filenames, record names, identifiers, timestamps, action entries, and free-form
cache issue text. `docs/MIGRATION_REPORT.md` is the compatibility contract;
ADR 0095 records the decision.
Version 0.6.8 advances this public projection to schema 2 solely to expose the
explicit duplicate disposition and its retained-in-place or not-applicable
review-storage state.
Version 0.6.9 advances the projection to schema 3 and adds only aggregate,
path-private managed-quarantine evidence. It distinguishes bytes removed from
the working namespace from physical storage reclaimed, which remains false.

Version 0.6.1 adds `--interactive` over the same loop. It requires terminal
input and asks one conservative `[y/N]` question for each successful or
status-one validation review, each pending reviewed apply, external quarantine,
and final sign-off. An affirmative answer authorizes only the current question.
Every accepted apply still dispatches exactly one child through the existing
apply path, and every child or bookkeeping change is followed by strict
lifecycle, binding, and collection-identity validation before continuation.
Successful-validation review and final sign-off are recorded in private restart
state so resume does not invent consent; they do not become preservation
evidence or deletion authority.

After the successful counterfactual simulation, `--run` pauses at duplicate
disposition and the coordinator performs no quarantine operation.
`--retain-dups` requires a real working `dups` directory when the simulation
found review files, keeps it in place, and records no pymo storage reclamation.
`--confirm-quarantine` remains available when a separately managed external
move has made the working `dups` path absent; it records only the human
checkpoint, not proof of external retention. A later `--run` executes final full validation and
pauses for review; one more `--run` executes ordinary observed verification and
reaches the final human-signoff boundary. A completed sequence remains eligible
for human sign-off only and does not authorize removal of source, baseline,
duplicate review storage, or working data.

Version 0.6.0 is released through PR #47 and exact merge
`9262b486a7c85b052d373c48c660aede1a64b39f`. Independent review accepted exact
owner head `7199905fe314a3fac42f211b75aa865be7b3bce7`; PR run `34639262941` and
exact-main run `34639895126` passed Ubuntu, pinned Fedora 42, macOS, and the
unconditional quality gate. Annotated tag `v0.6.0` peels to the merge and its
release run `34640387313` passed the tagged build and isolated-install proof.

Version 0.6.1 is released through PR #48 and exact merge
`bcf13b94c1c7c7b15412e34847f165c47f62ccc5`. Independent review rejected the
first candidate for premature release wording and for returning status 0 when
a pending status-one validation acknowledgement was declined. Exact corrected
owner head `11b096293e3ee6becdf9cb2eae827676b0f7429f` preserves status 1, leaves
restart state byte-identical on refusal, and received a no-findings renewed
review. PR run `34649427729` and exact-main run `34649758731` passed every
applicable platform and the unconditional quality gate. Annotated tag `v0.6.1`
has object `9254f253e5bcdffd633dda59d9584e6fc93876cd`, peels to the exact merge,
and release run `34650103933` passed its mainline, tagged-build, version, and
isolated-install checks. An independent tagged build produced wheel SHA-256
`d56be404aa73a9ad58970b0be0bae8a791329918ab198f356198f1fd2efde72e` and
source-distribution SHA-256
`90d54c2804443d70b282da63f4cc5c2c0cc1f174fcd400b6f23841de8b9c0d45`;
the iMac's uv-managed command reports `pymo 0.6.1`.

Version 0.6.2 is released through PR #50 and exact merge
`147b0e7ad9aec86848bb24688b2fb7e0a5ae8b89`. Independent review rejected
the first owner candidate with two high- and two medium-severity findings in
restart-history validation, descriptor-pinned outcome access, cache accounting,
and post-quarantine wording. Corrected exact owner head
`2fdcfed9fd81f3d7b6a9540cc403a82b7dba7709` received a no-findings renewed
review after independently reproducing all four corrections. All 524 tests
passed at 88 percent subprocess-aware coverage. PR run `34657437534` and
exact-main run `34657723232` passed Ubuntu, pinned Fedora 42, macOS, and the
unconditional quality gate. Annotated tag `v0.6.2` has object
`8f71a5e159b7794d98a9463f075c64c30a8e19c3`, peels to the exact merge, and
release run `34658094726` passed its mainline, tagged-build, version, and
isolated-install checks. An independent tagged build produced wheel SHA-256
`8d86cf2a742d101106bd161d406de37f0f2a90c4482a19f932f9a86a01c940ce` and
source-distribution SHA-256
`3e17cc0925f7b33f58e89b4b395fbdb0b03a32a4ad5b68439b4f5232099d02e3`;
the iMac's uv-managed command reports `pymo 0.6.2`.

Version 0.6.3 is released through PR #52 and exact merge
`564d6cbe7d6486923e857b49804824cc77fb3150`. Independent review accepted
implementation head `8ff9b402b70fd7374e28413654afc010af8eaf9c` without findings,
and renewed review found no issues in the final review-ledger-only owner delta
at `c4684329a73ed7bdabe6aad4e819b00446238119`. All 538 tests passed at
88 percent subprocess-aware coverage. PR run `34661469979` and exact-main run
`34661753796` passed Ubuntu, pinned Fedora 42, macOS, and the unconditional
quality gate. Annotated tag `v0.6.3` has object
`35291a0768f2bb52ac32446424a0cc0e45b9622c`, peels to the exact merge, and
release run `34662104080` passed its mainline, tagged-build, version, and
isolated-install checks. An independent tagged build produced wheel SHA-256
`31b9fb0d3e4ac6efbfed64549e20851dd277a81d3b010f0c775d9d00cac64be3`
and source-distribution SHA-256
`a12b47674a0fe77b1c0d617f91311456ea2338116c8933366ffc26a8164e0021`.
The installed tagged wheel resumed a synthetic run from only its explicit
private state directory, recovered its saved roots and options, advanced three
stages, and stopped at validation review. The iMac's uv-managed command reports
`pymo 0.6.3`.

Version 0.6.4 is released through PR #54 and exact merge
`df50fcc1bf38150f4752b35d4baff1a07b02cdb6`, based on prior product main
`22bd3417d297d7e87240c9cf7c76d0d76152360b`. It adds stable, deterministic,
path-private migration-report schema 1 through explicit `migrate --json`, using
the same selected aggregate projection as the human synopsis. It requires
existing private state and lock, emits no ordinary console text, combines with
no workflow or disclosure action, and rechecks the exact lifecycle, outcomes,
and collection identities before emission without new analysis or persistent
writes.

The final owner head `7c6dcea7036324c2375a406b2fed9456cb1d8e6a`
passes all 555 synthetic and real-FFmpeg tests at 88 percent subprocess-aware
coverage, Ruff, Black, mypy, every pre-commit check, clean source/wheel builds,
and isolated installed-wheel acceptance. Independent Terra-medium review first
accepted implementation head `5288f06` without findings. After disclosure and
finding-code hardening, renewed review accepted exact corrected implementation
head `383165e`; one final renewed review accepted the ledger-only owner head
`7c6dcea`, all from the separate clean detached reviewer worktree.

PR run `34665569792` and exact-main run `34665786636` passed Ubuntu, pinned
Fedora 42, macOS, and the unconditional quality gate. Annotated tag `v0.6.4`
has object `b5f814db5441d49e3ccbe73f6c345cf5bbfa7013`, peels to the exact merge,
and release run `34666044549` passed its mainline, tagged-build, version, and
isolated-install checks. An independent tagged build produced wheel SHA-256
`5032faeccbfcb2737061887bcb6d3a2ba4c28016f4da8c571e1bb3f350a3b9f6`
and source-distribution SHA-256
`409ba4d853a0b91d29ae5b9414647446c40c4d0d6ad26fbdc7738bd6ae022e6d`.
The installed tagged wheel drove all 24 empty synthetic migration stages to an
observed complete verdict, emitted byte-identical schema-1 reports through the
positional and resume locators, and rejected path disclosure with status 2 and
empty standard output. The iMac's uv-managed command reports `pymo 0.6.4`.

Independent Terra-medium review accepted exact release-truth candidate
`9617cd3f6874df108d5ce5d7df349edf89c56e12` without findings. The reviewer
verified the six-file documentation-only range, first-commit ADR reservation,
release date and status, hosted run evidence, local and remote annotated-tag
identity, path privacy, pre-commit gate, and clean detached reviewer worktree.

The completed implementation, reviewer, and tagged-build worktrees were clean
and removed only after their exact contributions were confirmed on released
`main`; the merged local implementation branch was deleted and its remote
counterpart is absent. No real collection was run and no retained baseline,
quarantine, comparison tree, media, or action history was changed or removed.

ADR 0090 keeps candidate documentation truthful until publication evidence
exists, then reconciles the latest `main` in a separate documentation-only
change. The immutable v0.6.1 tagged tree therefore retains its truthful
pre-publication `Unreleased` and release-candidate wording; the latest `main`
documentation is the authoritative post-tag release-status view.
ADR 0092 applies that same boundary to v0.6.2 without moving or recreating its
immutable tag.
ADR 0094 applies that boundary to v0.6.3 without moving or recreating its
immutable tag.
ADR 0096 applies that boundary to v0.6.4 without moving or recreating its
immutable tag.

Operational trials confirm that this fixed sequence reaches the intended
preservation outcomes, including reviewed validation findings and cache-backed
exact-video reuse. They also confirm that requiring a separate invocation for
nearly every state transition is tiring, easy to misuse, and poorly suited to
hours-long media analysis. Version 0.6.0 implements routine safe advancement
without crossing a decision boundary. Version 0.6.1 adds in-process interactive
checkpoint handling without weakening the stage engine's evidence or mutation
boundaries. Version 0.6.2 adds the human synopsis, and version 0.6.3 implements
the explicit saved-context locator. Version 0.6.4 releases stable
migration-report schema 1; it does not include unattended
authority, logging or visibility policy, duplicate disposition, queueing, or
scheduling.

Version 0.6.5 releases deliberately pre-authorized
unattended migration. Its private schema-1 policy binds the exact version,
canonical roots, saved options, ordered checkpoint decisions, and exact
aggregate typed evidence expected at every authorized boundary. Valid missing
or mismatched authority stops before the checkpoint with status 1; malformed,
unsafe, changed, or mismatched authority fails setup with status 2. The mode
stores the first policy payload digest in a separate create-once private
binding record and restart state, requires both to agree with byte-identical
authority on resume, rejects a log directory that is not owner-private or has
unsafe writable ancestry, and binds every reviewed mutation plan to
descriptor-pinned source bytes through the journal boundary. It
retains the existing one-stage engine, exact child statuses, external
human-managed `dups` quarantine, and no-delete boundary. ADR 0097 and
`docs/MIGRATION_POLICY.md` own the contract.

The final owner head `784f05c1f86075c33137900c771e1388949589d2`
passes all 585 synthetic and real-FFmpeg tests at 88 percent subprocess-aware
coverage, Ruff, Black, mypy, every pre-commit check, clean source and wheel
builds, and isolated installed-wheel acceptance. Independent Terra-medium
review accepted exact implementation head `a001bbe` without findings after the
owner resolved DIGEST-R01 and POLICY-R02 through POLICY-R06, then accepted the
final review-ledger-only head without findings. The separate clean detached
review reproduced the planned-source content boundary, real persisted-state and
replacement-policy attack, owner-private directory and trusted-ancestry rules,
the real root-owned sticky temporary-directory case, and interrupted initial-
state recovery.

PR #56 run `34678436108` and exact-main run `34678575789` passed Ubuntu,
pinned Fedora 42, macOS, and the unconditional quality gate. The protected
merge produced `b4a4c48ab0ce80f3021f13b2bc65e237b9859dec`. Annotated tag
`v0.6.5` has object `f3de0d009d9e92d7a093a08ba65be22eccca51bf`, peels to that
exact merge, and release run `34678764296` passed its mainline, tagged-build,
version, and isolated-install checks. An independent tagged build produced
wheel SHA-256
`b4ab05ba2575bfdc8ab8b00c6bf649754fdcd96c888c36eef3175394785b5eaf`
and source-distribution SHA-256
`9b262c46225f3e8788db654457476f0c6c00f192cfb2da7c79907d72ebad563f`.
The iMac's uv-managed command reports `pymo 0.6.5`.

Two retained real working-copy trials then exercised the tagged installed
command: one clean, routine collection and one collection with reviewed
validation findings plus exact image and video duplicates. Each unattended run
started from a fresh clone at the exact policy-bound working path. The routine
run completed and signed off in one invocation. The finding-heavy run crossed
only its exactly matching validation, preview, and apply authorizations, stopped
at the human-managed external-`dups` boundary, and completed after the intact
review tree was moved externally and the same policy resumed. Both final
reports recorded complete observed preservation and human sign-off. Independent
SHA-256 inventories proved the final working namespaces—and the retained review
tree in the duplicate-bearing case—exactly matched their separately reviewed
policy-source results by relative path and content instance.

The trials also confirmed the private-storage boundary: state below a
group-writable mount ancestry failed closed, while an owner-private state and
policy location below trusted ancestry succeeded. No baseline, historical
result, retained review tree, action history, or rollback evidence was deleted.

Independent post-tag review rejected initial documentation head `d7845cd`
because the canonical ADR index still ended at 0096. The owner added ordered
entries for the already-released product decision in ADR 0097 and this
release-truth decision in ADR 0098. Renewed review accepted corrected exact head
`368c876` without findings after checking the complete documentation-only diff,
release facts, privacy boundary, ADR links, and locked project gate. The final
review-ledger-only delta requires renewed exact-head review before publication.

ADR 0098 applies the post-tag release-truth boundary without moving or
recreating the immutable release tag. Detailed operational evidence from real
collections remains in the private Agent Relay record; the public repository
records only collection-neutral acceptance claims.

Version 0.6.6 is released under ADR 0099. It separates console logging,
explicit durable diagnostics, migration-private state and stage logs, human
synopses, and structured reports. Independent conventional console and file
thresholds retain `--verbose` and `--quiet`, keep every persistent surface
explicit, and change neither path disclosure nor migration authority. Private
coordinator state is schema 3 because the two saved thresholds are part of
exact invocation context.

Independent Terra-medium review accepted final implementation head
`00c852264f0aa89c4e9bbc6d111413f9cb7c7278` without findings. The complete
owner gate passed all 591 synthetic and real-FFmpeg tests at 88 percent
subprocess-aware coverage plus Ruff, Black, mypy, pre-commit, builds, and
installed-candidate checks. PR #58 run `34711419627` passed Ubuntu, pinned
Fedora 42, macOS, and the unconditional quality gate before the protected
merge produced `75bf41788297fc48570952d675f4af3e1d9ce8dd`. Exact-main run
`34711660008` passed the same platform set and aggregate gate.

Annotated tag `v0.6.6` has object
`32903f38eee561bedfe0a7a92d8cada74ba5a561`, peels to the exact merge, and
release run `34711926429` passed its mainline, tagged-build, version, and
isolated-install checks. A separate detached tagged build produced wheel
SHA-256
`d5912bb1863fbcbd8b6c6620f412cae18747702228f5c1b4af91865a739394de`
and source-distribution SHA-256
`22785b3b78342d5cfdfcb176f140b640294b01684c5f3da58ba1eb74396e1378`.
The wheel reports version 0.6.6, packages the exact repository Apache-2.0
license, contains no unsafe member names, and passed an installed logging
acceptance check. The iMac's uv-managed command reports `pymo 0.6.6`.

ADR 0100 applies the post-tag release-truth boundary without moving or
recreating the immutable release tag. No retained private media collection,
historical result, quarantine, action history, or rollback evidence was used,
changed, or removed for this logging-only release.

Independent post-tag review rejected initial release-truth head `e0ed45e`
because a later handoff paragraph still called 0.6.6 a candidate. The owner
corrected that stale wording, and renewed review accepted exact head `48b1c65`
without findings after checking the complete documentation delta, release and
tag facts, artifact hashes, privacy boundary, ADR ordering, and locked
documentation gate.

Version 0.6.7 is released under ADR 0101. It adds global
`--visibility full`, `private`, and `quiet` profiles over existing console and
path-disclosure controls while preserving the path-private default, opt-in
persistence, structured report schemas, and migration authority. Full selects
console `DEBUG`, ignored paths, and affected file paths where already
supported; private selects `INFO` without paths; quiet selects `WARNING`
without paths. Ambiguous combinations with individual console or disclosure
selectors fail before logging or collection work. Aggregate duplicate summary,
cache-status, and migration-report privacy contracts remain stronger than the
full profile. Migration stores only the existing resolved schema-3 options, so
resume semantics require no new private-state schema.

Independent Terra-medium review accepted implementation head
`76f79bdb45552ed9451ad77673fd312b0e179b65` without findings after the owner
rejected the first candidate for a profiled child-help defect. Renewed no-drift
review accepted final ledger head
`d07acffe5befae5f202b61f7d0c3df8bd70d13cb`. The complete owner and reviewer
gates passed all 606 synthetic and real-FFmpeg tests at 88 percent
subprocess-aware coverage plus the locked static, pre-commit, build, and
installed-candidate checks.

PR #60 full-platform run `34715221308` passed before the protected merge
produced `eac3a94a6d298ea87b56e470f106d7f3bb25746c`. Exact-main run
`34715467561` passed the same platform set and unconditional gate. Annotated
tag `v0.6.7` has object
`e489836f597d08398cefb95d4eecc69b9090f23c`, peels to that merge, and release
run `34715686329` passed. A detached tagged build produced wheel SHA-256
`fad2c9b5fe9e5b57bc42f8dc585c122dc1abc085efe2eb676f0e8813912aefbc` and
source-distribution SHA-256
`fff46b1390ee3fdbcecbea00692c2b3b9fbe0b77594beab69704592fd4bfc641`.
The artifacts carry version 0.6.7 and the exact Apache-2.0 license, packaging
safety and isolated tagged-wheel checks passed, and the iMac's uv-managed
command reports `pymo 0.6.7`.

ADR 0102 applies the separate post-tag release-truth boundary without moving
or recreating the immutable tag. The release changes only unified CLI
selection and forwarding plus collection-neutral tests and documentation. It
adds no diagnostic persistence, report-schema field, state discovery, media
mutation, checkpoint authority, duplicate disposition, quarantine movement,
queue, scheduler, deletion, or exact-media behavior. No retained private media
collection or rollback evidence was used, changed, or removed.

Version 0.6.8 is released under ADR 0103. It renames the
quarantine-only workflow boundary to `duplicate-disposition` and adds the
mutually exclusive `--retain-dups` action while preserving
`--confirm-quarantine`. Retained disposition requires the reviewed tree to
remain a real non-symbolic directory when review files exist, changes no media
or collection layout, and explicitly reports that pymo reclaimed no physical
storage. Interactive and schema-2 unattended modes bind the exact selected
choice; schema-4 restart state records it; schema-2 path-private reports expose
retained-in-place, not-applicable, pending, or external-unverified review
storage. Final full validation and ordinary verification remain unchanged and
fresh. The release adds no move, copy, delete, cleanup, queue, scheduler, or
exact-media authority.

Independent Terra-medium review accepted exact implementation head
`c34285f5ce8f0ed70707005bbfaac8eff87019e4` without findings, and renewed
review accepted final ledger head
`55a24cf7be02dc15c6fc91f7c6be04a74dea2a2b`. The complete owner gate passed
all 615 synthetic and real-FFmpeg tests at 88 percent subprocess-aware coverage
plus the locked static, pre-commit, build, artifact, and installed-candidate
checks.

PR #62 full-platform run `34724550036` passed before the protected merge
produced `07b250689332b1cb8d453aa578191bf75a253b5a`. Exact-main run
`34724753050` passed the same platform set and unconditional gate. Annotated
tag `v0.6.8` has object
`991d04f70b1c94036a12d93fde71958f065513c8`, peels to that merge, and release
run `34724948262` passed. A detached tagged build produced wheel SHA-256
`4b7f311c9b86f4fc450c006891283715e999decc56d55a6bec5a3241e0785e69` and
source-distribution SHA-256
`b0081faa7aa8cacde761a490b5c8acf5ffa326145c1880cc9ed7f02e27686ed9`.
The tagged artifacts carry version 0.6.8, safe relative members, and the exact
Apache-2.0 license. Isolated and uv-managed installations report `pymo 0.6.8`.
ADR 0104 records the separate post-tag release-truth reconciliation without
moving or recreating the immutable tag.

Version 0.6.9 is released under ADR 0106. It adds dry-run-first standalone and
coordinator-managed retention of the complete reviewed `dups` tree at one
explicit same-filesystem destination. The operation binds a complete
descriptor-pinned no-follow manifest, revalidates the exact plan before apply,
uses one atomic no-replace directory rename, appends strict collection action
history, and freshly verifies the retained tree. Exact-target undo and
interrupted-run recovery retain the same fail-closed content and endpoint
boundaries. Restart state, private outcomes, unattended policy, and the public
path-private report advance to schemas 5, 3, 3, and 3. The report distinguishes
bytes removed from the working namespace from physical storage reclamation,
which remains false on the shared filesystem. The release copies and deletes
nothing.

Independent Terra-medium review accepted exact final implementation head
`2388d5811cb8ae1708bfd4023fd6227fa7012b33` without findings after separate
design and working-tree audits. The complete owner gate passed all 655
synthetic and real-FFmpeg tests at 87 percent subprocess-aware coverage plus
the locked static, pre-commit, build, artifact, and installed-candidate checks.

PR #65 full-platform run `34781201431` passed before the protected merge
produced `2d24cc4afb631ab154e293605caee9b5ec867e4f`. Exact-main run
`34781522839` passed the same platform set and unconditional gate. Annotated
tag `v0.6.9` has object `a4571f5acff7fe7eb75a711556b55e589f9c0f11`,
peels to that merge, and release run `34781773024` passed. A detached tagged
build produced wheel SHA-256
`a6d82305f17df9b58cf4617d7f65181daf7d3713efd5480470b2123b6ca47d76`
and source-distribution SHA-256
`a5dc3e2fae4712cacce725455ee5786c4ec09aec3fee3bc2a668f326bad36c46`.
The tagged wheel passed isolated preview, apply, verification, undo-preview,
and exact restoration of a synthetic retained tree. The iMac's uv-managed
command reports `pymo 0.6.9`. ADR 0107 records the separate post-tag
release-truth reconciliation without moving or recreating the immutable tag.

Version 0.6 is now closed. Version 0.7.0 delivers the distinct capacity-checked
cross-filesystem copy, verify, and no-replace publication protocol under ADR
0110, with release truth in ADR 0111. It never becomes a fallback inside the
same-filesystem rename contract. Version 0.7.1 delivers reviewed authoring of
the exact private policy already consumed by unattended execution. Queueing
shipped in 0.7.2 through 0.7.5. Scheduling is planned for 0.8 under ADR 0125.

## Media validation

`src/pymo/validate.py` implements media-non-mutating
`pymo validate COLLECTION` over any collection layout. It never repairs,
quarantines, moves, renames, deletes, creates duplicate trees, or appends action
history. By default it may write only fresh disposable validation evidence;
`--no-cache` performs no cache reads or writes, while `--cache PATH` keeps
derived state outside the collection.

The standard profile uses Pillow integrity verification for supported images
and local ffprobe structure inspection for non-empty videos. `--full` also
loads every image frame and decodes selected video/audio streams completely
through local FFmpeg. Standard validation uses bounded workers; a full run
containing video reports and uses one worker so full FFmpeg decodes remain
sequential.

`--reuse-validation` is an explicit acceleration mode. It can reconstruct a
prior healthy, warning, or error result only from a strict exact match and only
after reopening the current path safely; misses are checked freshly. It is not
the default and must not replace fresh validation for migration sign-off.

Text and schema-2 JSON aggregate severity/code findings without collection
names, root paths, or filenames. `--show-files` adds collection-relative
affected paths, while `--show-ignored` remains a separate opt-in. Status 0 means
no error-severity finding, 1 means health errors or incomplete cache publication
were reported, and 2 means the command could not run safely. Animated or
multi-page images are counted, not
classified as corrupt. A file whose media extension carries a positively
identified non-media content signature is reported as a warning-severity
naming mismatch, is never probed or decoded, and is counted as a non-media
file rather than as a picture or video. Unsupported recognized formats remain warnings rather
than unverified claims of corruption. Unreadable subtrees are health errors,
native-tool diagnostics are discarded, and concurrent changes supersede
decoder conclusions. Known decoder failures become per-file findings and do not
abort inspection of healthy neighboring media. Pillow and native tools read
inherited stable descriptors, not a pathname that can be redirected after
preflight. When caching is enabled, the same descriptor is freshly hashed and
its result publishes afterward in bounded atomic batches. Old health never
satisfies a normal current request. Health evidence remains distinct from
user-authored ignore policy.

Video reports also distinguish a confidently misnamed real container from
non-media content wearing a media extension. The former is
`container_extension_mismatch`, requires an extensionless ffprobe content score
from 50 through 100 plus a mapped family, and is warning-only. It uses the
standard probe already in progress and is retained even when a subsequent full
decode produces `invalid_video`.

## Logging

`src/pymo/logging_config.py` routes all command output through the standard
library logging package while preserving readable text expected by existing
behavioral tests.

- Default `INFO` messages go to stdout.
- Warnings/errors go to stderr.
- `--verbose` enables diagnostic `DEBUG` output.
- `--quiet` keeps only warnings and errors.
- `--console-log-level` independently accepts `DEBUG`, `INFO`, `WARNING`,
  `ERROR`, or `CRITICAL` and conflicts with `--verbose` and `--quiet`.
- `--log-file PATH` creates a timestamped local log only at the requested path.
- `--file-log-level` independently selects an explicit file's threshold. It
  requires `--log-file` for ordinary commands; under `migrate` it controls the
  already-private per-stage logs and is saved in restart state.
- Normal human-readable command logging prefixes every physical console line
  with an ISO timestamp by default.
- `--no-timestamps` omits console timestamps; `--timestamps` remains accepted
  for compatibility and explicit invocation.
- Structured JSON, help, version, and argument-parser output remain unprefixed.
- Explicit log files timestamp every physical line, including lines contained
  inside one multi-line message, regardless of the console timestamp choice.
- New explicit diagnostic files use mode `0600`, append without truncation,
  and reject symbolic-link, non-regular, or multiply linked leaves. Pymo never
  rotates, prunes, replaces, or deletes them.
- `--show-ignored` explicitly adds relative ignored paths; `--verbose` alone
  never reveals them.
- No persistent log is created by default.

Version 0.6.7 adds `--visibility full`, `private`, and `quiet`.
Full chooses console `DEBUG` and the existing ignored/file disclosure options;
private chooses `INFO` without paths; quiet chooses `WARNING` without paths.
The path-private default remains unchanged. Profiles conflict with individual
console and disclosure selectors, do not select a private-file threshold or
create a log, and cannot weaken an aggregate summary or stable path-private
report mode.

Separating console output, explicitly requested durable diagnostics, restart
state, and reports plus conventional log-level selection is the bounded
version 0.6.6 release. ADR 0101 defines the separate version 0.6.7 profile
layer and declines a `--debug` alias because debug severity and full path
disclosure are intentionally different choices.
Whether diagnostic persistence ever becomes automatic remains undecided.
Default path-bearing logs or default path disclosure would conflict with the
present opt-in privacy rule, report-only command guarantees, read-only
collections, and two-root migration verification unless those boundaries
receive an explicit design, compatibility decision, and ADR.

Do not put media bytes or unrelated metadata into exceptions or diagnostics.
Scan JSON is the first machine-readable result contract; human command output
continues to use logging. Every normal non-JSON CLI run ends with total elapsed
time. Long stages use `src/pymo/progress.py` for aggregate file/data rates and
observed ETA. ETA requires at least three completed observations. Active-item
heartbeats contain no completed-work rate or ETA. Completed-work reports use
stable count milestones plus due time intervals and never force a line for
every item; no filenames or fabricated reference speeds enter those metrics.

## Dependencies and environment

Python 3.11 or newer is required. Runtime dependency: Pillow. Development
dependency: pytest. Both are declared in `pyproject.toml`, and exact development
resolutions are committed in `uv.lock`.

uv 0.12 or newer manages Python selection, the project `.venv`, dependency
locking, command execution, and builds. Hatchling is the PEP 517 build backend;
hatch-vcs derives PEP 440 package versions from Git tags. The runtime version
comes from installed distribution metadata through `importlib.metadata`.
Neither uv nor Hatch is required to run an already installed wheel.

FFmpeg/ffprobe remain external runtime dependencies to keep native binary
origin, licensing, and updates explicit. The current development machine has a
Homebrew FFmpeg installation available; tests skip real integration cases when
the executables are absent.

Setup and verification:

```bash
uv sync --locked
uv run pymo --version
uv run --locked ruff check src tests
uv run --locked black --check src tests
uv run --locked mypy
uv run --locked pre-commit run --all-files
uv run --locked pytest
uv build
```

## Test coverage state

The suite is entirely synthetic and temporary. Current coverage includes:

- organizer dry run, apply, verification, collisions, nested layouts, content
  classification, symbolic-link safety, empty-directory restoration, reruns,
  removed CSV option refusal, `dups` protection, default OS-metadata ignores,
  custom-directory protection, custom classification extensions, and
  ignored-only source trees;
- fail-closed recursive and flat discovery, including late traversal errors
  after visible media, enumerated ghost names, changed walk categories, and
  proof that organization, renaming, undo, and both duplicate finders create no
  new state from an incomplete namespace;
- renamer parsing and cleanup across varied filename structures, deterministic
  names, configurable additive noise tokens, collisions, apply/undo, and
  `dups` protection;
- truthful-extension preview/apply/undo for verified images and real MPEG
  transport streams, valid synonym retention, all-frame corruption refusal,
  TIFF-derived raw protection, shared/audio-family ambiguity, raw elementary
  streams, weak and malformed evidence, non-media `.ts` protection,
  extensionless naming, exact packaged policy coverage, collision naming,
  `dups` and ignored-path protection, incomplete discovery, descriptor path
  replacement, stable target rehashing, and cross-tool undo dependencies;
- action journal ordering, strict lifecycle grammar, no-follow opening,
  descriptor-relative atomic moves, late target collision refusal, interrupted
  run recovery, stable identity calculation, conflict refusal, cross-tool
  dependencies, and ordered undo;
- image exact-pixel equivalence across metadata/format differences, strict
  folder ownership, storage accounting, collisions, removed compatibility-
  option refusal, configurable inspection extensions, dry run/apply/undo, and
  review-tree restoration;
- adversarial image decode path swaps that prove Pillow reads the pinned
  collection descriptor rather than unrelated replacement content;
- real FFmpeg byte-copy/remux matches, different-audio and different-timing
  non-matches, corrupt and multi-audio skips, strict ownership, collisions,
  incremental preview cache, interruption recovery, cache opt-out, concise
  path-private summary output, sidecar
  behavior, cross-tool undo dependencies, missing runtime errors, and local-
  descriptor-only/no-capture command construction;
- adversarial video classification, probing, and fingerprint path swaps that
  prove unrelated replacement content is never read;
- adversarial SQLite cache path swaps that prove cache reads remain pinned to
  the original collection file and then fail closed on the changed pathname;
- concurrent-writer, interrupted-staging, cache-publication substitution, and
  lock-substitution tests that prove merged updates, durable atomic publication,
  preserved prior state, and no writes through an outside path;
- read-only cache status for missing, shared, legacy, malformed, substituted,
  externally located, concurrently replaced, current-observation, stale-
  observation, and symbolic-link-parent cases, including JSON privacy and
  proof that no cache lock or collection state is created;
- image, video, and combined cache warming for empty, complete, incomplete,
  reused, setup-invalid, and explicitly external cache runs, including proof
  that media, duplicate trees, action history, and read-only source cache state
  are not written;
- targeted image, video, standard-validation, and full-validation refresh,
  including forced recomputation, unrelated-record retention, external cache
  isolation, profile separation, selector-specific argument rejection, media
  immutability, and real FFmpeg execution;
- fresh standard/full validation evidence for healthy and invalid content,
  strict runtime/context payloads, byte-identical files with distinct
  extensions, local/external/disabled cache modes, old-health non-reuse, cache
  status recognition, JSON schema 2 privacy, and invalid-cache refusal;
- explicit validation reuse for unchanged exact matches, changed/profile/runtime
  misses, external caches, cached error outcomes, decoder non-invocation on a
  hit, post-lookup replacement rejection, and real FFmpeg full-decode evidence;
- confident container-family validation across mocked and real MP4, MOV,
  Matroska/WebM, MPEG-TS, and raw MPEG evidence, including shared families,
  weak/malformed probes, output privacy, and later full-decode failure;
- historical validation evidence accepted as stale and non-reusable by
  preflight/status, then upgraded through standard and full targeted refresh
  without losing historical or unrelated records;
- directional fresh-byte migration coverage across renamed and reorganized
  trees, duplicate reduction and destination extras, missing content, ignored
  and pymo-owned state, symbolic links, traversal/read/change failures, root
  overlap, path privacy, and zero-write behavior;
- exact displayed-image migration coverage for metadata- and format-varied
  still images, genuinely different pixels, byte-represented no-op cases,
  source/destination decode failures, schema-2 privacy, and unchanged
  duplicate-finder semantics;
- strict decoded-video migration coverage for supported remuxes, different
  audio, invalid structure, native-tool demand, decode timeouts, schema-3
  privacy, zero writes, and unchanged video-finder/cache behavior;
- simulated without-`dups` preservation across byte, exact-image, and real
  strict-video representatives, separate review storage, physical multiplicity,
  unsafe review entries, full physical final stability, path/ignore privacy,
  a regular file named `dups`, and zero-write behavior;
- guided migration zero-write planning, fixed common-option persistence,
  schema/version/root binding, filesystem-identity root and log separation,
  private state and log permissions, one-child execution, separate apply
  authorization, setup-versus-finding exit statuses, exact child-status
  stopping, reviewed validation acknowledgement, absent-`dups` confirmation,
  malformed and out-of-order state refusal, a complete installed-CLI traversal
  of every stage over temporary empty collections, and foreground safe-loop
  chaining that stops before applies and quarantine, preserves validation and
  exact-status boundaries, rejects between-stage root or restart-binding
  replacement, and reaches final evidence without claiming human sign-off;
- private typed migration outcomes and path-private human synopses across
  not-started, pending, failed, simulated, observed, unsigned, and signed-off
  states, including exact stage/status/result validation, measured child
  durations, duplicate preview-versus-isolation language, potential storage
  accounting, malformed or unsafe outcome refusal, and proof that missing
  outcome data cannot advance a successful child;
- unified CLI version, default no-log behavior, explicit logging, verbose mode,
  quiet mode, global option forwarding, default ignored-name privacy, and
  explicit relative ignored-path output;
- command runtime summaries, default and explicitly controlled ISO console
  timestamps, timestamped multi-line file logs, deterministic duration/rate/ETA
  formatting, exact-video stage timing, stable
  ten-milestone completed-work cadence, no forced per-item rows, early-ETA
  suppression, and distinct path-private long-FFmpeg heartbeat behavior;
- typed configuration parsing, immutable/additive defaults, validated media
  extensions, MIME types, noise tokens and timeout, alternate-config
  selection, invalid-schema refusal, and config self-protection;
- centralized collection-path derivation and duplicate-tree recognition;
- fixed-name action-log non-detection and removed v0.1 interface refusal;
- path-private fast and checksum scan reports, stable JSON, bounded worker
  validation, readiness recommendations, and explicit cache-state guarantees;
- dynamic package metadata, packaged TOML data, runtime/distribution version
  agreement, and the selected Hatchling plus hatch-vcs configuration.

Run the committed quality gates and complete suite after every change. Release
review also runs subprocess-aware coverage. Do not
replace real FFmpeg integration coverage with mocks alone.
`docs/CODE_REVIEW.md` records findings, severity, target release, and durable
resolution state; keep it synchronized as each release closes a group.

## Research and roadmap

`docs/RESEARCH.md` records evaluated products, privacy evidence, licensing
cautions, and open design questions that are not committed to a release.
`docs/ROADMAP.md` is the promoted delivery plan, with one primary purpose per
patch through the version 0.1 foundation, version 0.2 inspection and hardening,
version 0.3 stabilization, version 0.4 preservation and cache foundation, and
version 0.5 migration-verification and production-readiness sequence, the
version 0.6 operator-experience sequence promoted by ADR 0087, and the version
0.7 orchestration continuation allocated by ADR 0105 and refined by ADR 0108.
`docs/CHANGELOG.md` is the shipped-behavior record. Keep these roles separate
instead of maintaining duplicate feature inventories.

`docs/MIGRATION.md` is the production collection-by-collection runbook. It
distinguishes source, unchanged baseline, working collection, and retained
quarantine; names every current command boundary; keeps persistent logs opt-in;
and requires fresh verification plus human sign-off after each applied stage.
Version 0.5.11 coordinates that sequence, while the runbook remains the
operational authority.

`scan` is implemented; do not rename it to `inspect`.

## Git policy

This project uses concise one-line commits authored as `nachiketbhujbal` with
the account-specific GitHub no-reply address. `origin` is the approved personal
repository at `git@github.com:nachiketbhujbal/python-media-organizer.git`, using
a repository-specific deploy key. Push commits or release tags only when the
user explicitly approves that release. Confirm private collection data and
generated state are absent before every commit.

Ordinary changes now use one short-lived branch and pull request per cohesive
release. The pull request and resulting `main` push always publish one
`quality-gate`: documentation-only changes run the lightweight gate, while
executable, packaging, toolchain, and workflow changes run Ubuntu, pinned
Fedora, and macOS. Ordinary branch pushes do not run CI, manual dispatch runs
the full platform set, and a `v*` tag runs the narrower Linux release workflow.
No workflow runs while repository Actions is disabled. See ADR 0081. The v0.3.6
workflow merge was the one-time bootstrap because the check could not be
required until the workflow existed on `main`. GitHub CLI is authenticated for
pull-request and Actions management; the repository deploy key remains the
scoped Git transport credential. GitHub's
`delete_branch_on_merge` repository setting is enabled, so merged remote head
branches are removed automatically; local branch deletion and remote-tracking
pruning remain local maintenance. See `docs/CONTRIBUTING.md` for the safe
sole-maintainer ruleset.

An AI assistant's branch carries its own prefix, `claude/<type>/<slug>` or
`codex/<type>/<slug>`, adding the target version as `<type>/v<x.y.z>-<slug>`
when the work is scheduled for a release. The merge commit preserves that name,
so attribution stays visible without changing the one-line, maintainer-authored
commit convention. A branch reserves the next free `docs/adrs/` number when it
starts, claims it in its first commit, names it in the pull request, and
re-checks it against the target branch immediately before merge, renumbering on
conflict; claiming alone cannot prevent two branches selecting the same number.

Each release has one owner and one reviewer, never two co-owners. The owner
writes implementation, tests, documentation, and review-ledger resolutions on
the release branch; the reviewer does not commit there, but reports findings
through its own channel for the owner to apply or dispute with evidence.
Ownership follows the risk rather than a rotation, and one assistant coordinates
the pull request, CI, merge-commit verification, tag, and installed-version
proof after the maintainer authorizes each external boundary. The maintainer may
waive a review, and a waived review is recorded in `docs/CODE_REVIEW.md` as
follow-up debt rather than skipped silently.

Evidence and tests settle technical disputes: a measured or traced result
outranks an inferred or assumed one. The maintainer is the final product and
policy tiebreaker, unresolved dissent is recorded rather than averaged away, and
a third restatement of a position is an escalation rather than further review.
ADR 0077 is the durable decision.

The repository is public under GitHub Free. GitHub API readback confirms a
no-bypass `main` ruleset that requires an up-to-date pull request, resolved
conversations, the configured hosted checks, and blocks deletion and force
pushes. A separate `refs/tags/v*` ruleset blocks tag update and deletion. These
live controls supersede ADR 0046's former private-Free eligibility boundary.

ADR 0081 records the accepted risk-managed transition. Actions is enabled with
read-only workflow tokens, immutable action references, GitHub-owned actions
plus the selected uv setup action, and maintainer approval for every external
contributor. Version 0.5.8 changes the required status interface to the
unconditional GitHub-Actions-owned `quality-gate`, adds event-scoped platform
work and tag artifact proof, and places issue forms plus security guidance on
`main`. Structured issue intake and private vulnerability reporting are enabled
only after those files land and are then verified by API readback.
