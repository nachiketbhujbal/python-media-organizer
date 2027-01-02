# Adversarial code review

This is the durable finding ledger for the pre-validation review begun on
2026-08-22. It covers every file under `src/pymo`, the complete test suite,
package metadata, release documentation, and independent lint, type, complexity,
and coverage checks. Findings stay here after resolution so their reasoning and
release history remain auditable.

Severity means impact if the condition occurs, not likelihood. `Accepted` means
the behavior is deliberate and documented; it does not mean a defect was
ignored.

## Findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| REV-001 | High | Action execution validates only the final path and immediate destination parent. A path component replaced by a symbolic link between planning and execution can redirect a move outside the collection. | 0.2.3 | Resolved |
| REV-002 | High | The JSONL parser accepts unknown, duplicated, and out-of-order lifecycle events and does not reconcile a commit's recorded action count. Corrupt or edited history must fail closed before undo. | 0.2.3 | Resolved |
| REV-003 | High | Exact image/video grouping can become stale if a source or retained file changes after analysis but before an applied move. The apply path re-hashes moved copies but does not compare them with the analyzed state or revalidate the keeper. | 0.2.4 | Resolved in ADR 0022 |
| REV-004 | Medium | File identity hashing captures stat data only before reading. A concurrently changing file can produce an internally inconsistent identity record. | 0.2.3 | Resolved |
| REV-005 | Medium | A corrupt or incompatible video SQLite cache is silently treated as empty, then may abort only after an expensive decode; malformed row values can also escape as uncontrolled exceptions. | 0.2.4 | Resolved in ADR 0023 |
| REV-006 | Medium | Some malformed Pillow/ffprobe inputs can escape the conservative per-file skip boundary, including decompression-bomb exceptions, non-object stream entries, and non-finite rotation/time values. | 0.2.4 | Resolved |
| REV-007 | Low | The video finder resolves FFmpeg before discovering whether enough videos exist to compare, so an empty or single-video collection can fail for a dependency it does not need. | 0.2.4 | Resolved in ADR 0024 |
| REV-008 | Medium | Checksum scan results can combine an old size with new bytes when files change during a run, and disappearing files can remain in inventory totals without a clear changed-file warning. | 0.2.5 | Resolved in ADR 0025 |
| REV-009 | Medium | Ctrl-C or an unexpected command failure bypasses the final elapsed-time message; a video run can therefore end with neither a clean status nor its observed runtime. | 0.2.5 | Resolved in ADR 0026 |
| REV-010 | Medium | Large command entry points mix discovery, analysis, reporting, cache work, planning, mutation, and verification. This raises change risk and makes safety branches difficult to unit test. Layout checks and size formatting are also duplicated. | 0.2.6 | Resolved in ADR 0027 |
| REV-011 | Medium | The repository had no committed lint, format, static-type, or pre-commit gate. Independent Ruff and type-checker runs found real defects plus inconsistent imports and formatting. | 0.2.2 | Resolved |
| REV-012 | Medium | Most CLI behavior tests run child processes, so ordinary coverage reports cannot observe those executed lines. Critical malformed-history, concurrent-change, cache-corruption, and interrupted-command branches were untested. | 0.2.2-0.2.6 | Resolved in ADR 0028 |
| REV-013 | Low | `fcntl` makes action history POSIX-only at import time, but the supported-platform boundary was not documented in package metadata or user documentation. | 0.2.2 | Accepted in ADR 0020 |
| REV-014 | High | A destination created after the last existence check could be overwritten by the underlying rename. Collision refusal needs to be atomic, not only a preflight convention. | 0.2.3 | Resolved in ADR 0021 |

## Validation review findings

The same adversarial method was repeated after the first validation release.

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| VAL-001 | High | Default human-readable validation output disclosed the absolute collection root even though the path-private report contract excludes collection names and roots. | 0.3.1 | Resolved in ADR 0030 |
| VAL-002 | Medium | Recursive directory-walk errors were not supplied to an error callback, so an unreadable subtree could be silently omitted while the report appeared complete. | 0.3.1 | Resolved in ADR 0035 |
| VAL-003 | Medium | Native video tools captured broader metadata and diagnostic output than validation needs, increasing memory use, output instability, and the chance of filename disclosure. | 0.3.1 | Resolved in ADR 0033 |
| VAL-004 | Medium | A decoder failure could be recorded before the final state check, mislabeling a concurrently replaced file as corrupt. | 0.3.1 | Resolved in ADR 0034 |
| VAL-005 | Low | Video validation relied on an assertion for a runtime dependency and accepted video streams without checking their codec name or positive dimensions. | 0.3.1 | Resolved |
| VAL-006 | Medium | Validation discovery and video inspection mixed traversal, classification, stream policy, decoding, and reporting through branch-heavy functions and long positional interfaces. | 0.3.2 | Resolved in ADR 0036 |
| VAL-007 | High | Validation checks path state before and after content reads, but a hostile pathname swap could still redirect Pillow or a native tool to a symbolic link during the read itself. | 0.3.3 | Resolved in ADR 0037 |
| VAL-008 | High | Content SHA-256 alone cannot key complete validation results because extension and detected-kind context can produce distinct findings for byte-identical files. | 0.4.11 | Resolved with a canonical semantic-context plus exact-runtime evidence namespace in ADR 0070 |
| VAL-009 | High | Persisting an earlier healthy result must not let ordinary or full validation skip a current descriptor-pinned probe or decode. | 0.4.11 | Resolved by write-after-fresh-read evidence with no cached-result consumer |
| VAL-010 | Medium | Validation evidence needs the external writable-cache and complete opt-out boundaries required for analyzing read-only sources without unannounced state. | 0.4.11 | Resolved with explicit `--cache`, `--no-cache`, schema-2 report facts, and integration coverage |
| VAL-011 | Medium | Validation observations and results could diverge if published through separate SQLite replacements or if malformed known evidence were accepted. | 0.4.11 | Resolved with strict runtime/payload decoding and one atomic batch publication |
| VAL-012 | High | Cache-assisted validation must not accept content evidence solely by SHA or a stale pathname observation; profile, semantic context, runtime, and exact current file identity all affect compatibility. | 0.4.12 | Resolved with one coordinated exact-key lookup plus descriptor-pinned hit revalidation |
| VAL-013 | High | A file can change after a compatible cache row is selected but before its result enters the report. | 0.4.12 | Resolved by reopening every proposed hit through the stable collection descriptor boundary and treating change as a miss |
| VAL-014 | Medium | Reusing cached error/warning results must preserve ordinary health counts, privacy, and exit status rather than treating cache hits as implicitly healthy. | 0.4.12 | Resolved by reconstructing the strict persisted findings into normal `ValidationResult` records |
| VAL-015 | Medium | A cache-assisted full validation mode could accidentally become the default and weaken the current-read contract needed for preservation checks. | 0.4.12 | Resolved with the explicit `--reuse-validation` opt-in and always-fresh default regressions |
| VAL-016 | High | Validation discovery fell back to the filename extension even after the content signature positively identified non-media content, so a healthy source file sharing an extension with a media container was probed as media and reported as a decode error at failing exit status. | 0.5.5 | Resolved in ADR 0078 |
| VAL-017 | Medium | The packaged generic content types listed only the empty-result spelling produced when the utility reads a pathname, while descriptor-pinned callers read standard input and receive a different spelling, so an empty media file depended on the extension fallback that VAL-016 removed. | 0.5.5 | Resolved by packaging both spellings |
| VAL-018 | Medium | Comparing ffprobe's exact demuxer label to an extension would falsely accuse containers that share one reported family, while accepting every selected demuxer would overstate weak elementary-stream evidence. | 0.5.6 | Resolved in ADR 0079 with packaged family mappings and an extensionless content-score boundary from 50 through 100 |
| VAL-019 | Medium | Full video decoding occurred inside the probe-inspection helper, so a later decode exception discarded already established stream, duration, and container findings before the generic invalid-video result was built. | 0.5.6 | Resolved by committing probe findings before the optional full-decode stage, with a combined-failure regression |
| VAL-020 | Low | The container mismatch helper's fail-silent path for missing or malformed top-level ffprobe format evidence was documented but had no direct regression test. | 0.5.6 | Resolved with focused missing-key and non-object payload coverage |

## Truthful-extension correction review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| EXT-001 | High | Inferring a canonical suffix from Pillow's runtime registry or every ffprobe family would make correction platform-dependent and would guess across shared MOV/MP4/3GP and Matroska/WebM evidence. | 0.5.9 | Resolved in ADR 0082 with immutable packaged canonical/synonym maps and no correction mapping for shared demuxer families |
| EXT-002 | High | A file replaced after content inspection but before journal planning could receive a correction derived from the prior file unless the mutation identity is bound to the same descriptor-pinned evidence. | 0.5.9 | Resolved by hashing the evidenced stable descriptor, carrying its exact file state into action construction before journal creation, and refusing a changed source |
| EXT-003 | Medium | Existence-only post-apply verification would prove that a target name exists without proving it still contains the evidenced bytes that authorized correction. | 0.5.9 | Resolved by reopening every target through the stable collection descriptor boundary and checking device, inode, size, and complete SHA-256 after apply |
| EXT-R01 | High | Pillow reports TIFF-derived DNG, CR2, and NEF camera raw files as `TIFF`, so the initial map renamed irreplaceable raw identities to `.tif`. | 0.5.9 | Resolved by removing TIFF correction authority, explicitly protecting TIFF and TIFF-derived packaged extensions, and adding multi-extension raw regressions |
| EXT-R02 | Medium | Packaged correction validation checked mapped membership but not complete mapped-or-protected coverage, so a future classified extension or video family could silently gain mutation authority. | 0.5.9 | Resolved with exact image-extension and video-family coverage, disjointness, synonym-consistency validation, and a negative unaccounted-extension regression |
| EXT-R03 | Medium | Runtime ffprobe assigns raw MPEG elementary streams a score just above the generic threshold, allowing `.m2v` content to be mislabeled as the `.mpeg` program-stream container. | 0.5.9 | Resolved by making `mpegvideo` an explicitly protected non-authoritative family and retaining real-FFmpeg elementary-stream coverage |
| EXT-R04 | Medium | Pillow `verify()` is plugin-dependent and did not reject truncated BMP, GIF, or JPEG inputs even though the release contract said corrupt mapped images remain untouched. | 0.5.9 | Resolved by reopening the pinned descriptor after verification, requiring the same format, fully decoding every frame, and testing truncation across every mapped format |
| EXT-R05 | Medium | Audio-primary ASF with a still cover stream satisfies both content classification and the one-video-stream gate, so an ordinary `.wma` could be renamed `.asf`; Ogg and RealMedia share the same audio-capable ambiguity. | 0.5.9 | Resolved by protecting ASF, ASF-old, Ogg, and RealMedia families and adding a real-FFmpeg audio-primary ASF regression |
| EXT-R06 | Low | Extensionless conclusive media receive a canonical suffix, but the initial README and ADR described only replacement of an existing final suffix. | 0.5.9 | Resolved by documenting the extensionless case and pinning it with a CLI regression |

## Without-dups simulation review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| SIM-001 | High | Excluding `dups` during ordinary discovery would hide its physical content and could let a stale or incomplete view masquerade as the destination that actually exists. | 0.5.10 | Resolved by hashing the complete physical destination first, then deriving an explicit opt-in comparison view while reporting the review inventory separately |
| SIM-002 | High | A review-tree representative could continue to satisfy exact pixels or strict playback after being removed only from byte coverage. | 0.5.10 | Resolved by passing the same filtered destination inventory through byte, image, video, multiplicity, destination-only, and final layered accounting, with image and real-FFmpeg video regressions |
| SIM-003 | High | Revalidating only the filtered comparison view could miss a concurrent change under the physical review tree and overstate the counterfactual evidence. | 0.5.10 | Resolved by retaining the complete physical destination inventory for final namespace and file-state revalidation |
| SIM-004 | Medium | A complete counterfactual result could be mistaken for observed post-quarantine preservation or deletion authority. | 0.5.10 | Resolved by schema-5 observed/simulated mode, simulated labels on every verdict, a quarantine-review-only disposition, and required ordinary post-move verification |
| SIM-005 | Medium | Treating any entry named `dups` as the review tree would incorrectly exclude a root-level regular file with that name. | 0.5.10 | Resolved by requiring the canonical path to be a discovered directory before excluding descendant regular files |
| SIM-006 | Medium | Filtering review-tree problems together with its regular files would convert unsafe, unreadable, ignored, or unstable evidence into apparent absence. | 0.5.10 | Resolved by filtering only stable regular comparison files, retaining fail-closed physical evidence, and preserving independent `--show-files` and `--show-ignored` disclosure boundaries |
| SIM-R01 | High | Lexical path equality failed to recognize a canonically reachable review directory whose stored spelling differed on a case-insensitive filesystem, allowing its files to satisfy simulated preservation. | 0.5.10 | Resolved after independent review by matching the canonical no-follow directory identity to its discovered root-level path, with a filesystem-aware cross-platform regression |
| SIM-R02 | Low | The README exit-status contract did not distinguish simulated status 0 from an observed result eligible for final sign-off. | 0.5.10 | Resolved after independent review by documenting status 0 as quarantine-review eligibility in simulated mode and requiring an ordinary observed sign-off result after the move |

## Guided-migration review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| GUIDE-001 | High | An unattended coordinator could continue from a failed or warning-status child into mutation, hiding the actual command outcome behind a batch result. | 0.5.11 | Resolved in ADR 0084 by executing at most one child per invocation, returning its real status, stopping state advancement on failure, and permitting only reviewed validation status 1 through a separate recorded acknowledgement |
| GUIDE-002 | High | Treating successful restart state as current scan, health, or preservation evidence would let a resumed migration skip reads after either collection changed. | 0.5.11 | Resolved by making state workflow bookkeeping only and retaining fresh child validation and ordinary directional verification at every required boundary |
| GUIDE-003 | High | Collapsing preview and apply into one coordinator stage would remove the child command's dry-run review boundary. | 0.5.11 | Resolved with distinct preview and apply stages plus a second explicit coordinator `--apply` required only at the pending mutation checkpoint |
| GUIDE-004 | Medium | Default or collection-local coordinator logs and state would expose private paths without opt-in and could contaminate migration evidence. | 0.5.11 | Resolved with a zero-write no-log-directory mode and one explicit private directory required to be distinct and non-nested with both collections; state and unique attempt logs use private permissions |
| GUIDE-005 | High | Automating the removal or quarantine of `dups` would add an unreviewed cross-filesystem mutation/deletion boundary and could destroy undo prerequisites. | 0.5.11 | Resolved by stopping after simulation, performing no quarantine operation, and requiring an explicit human confirmation only after the working `dups` path is absent; fresh final observed proof still follows |
| GUIDE-006 | Medium | Malformed, substituted, concurrent, cross-version, or out-of-order restart state could dispatch the wrong stage or options. | 0.5.11 | Resolved with a no-follow regular-file boundary, dedicated lock, strict exact-key schema and lifecycle validation, root/version/option binding, size limits, and atomic private publication |
| GUIDE-R01 | High | Lexical root comparisons allowed one directory reached through case or Unicode aliases to serve as both baseline and working collection, or allowed private logs inside a collection, making the nominally unchanged baseline mutable and contaminating evidence. | 0.5.11 | Resolved with device-and-inode ancestry checks for existing roots and not-yet-created log-directory leaves, plus a filesystem-aware regression that preserves genuinely distinct case-sensitive directories; independently closed at `f073132` |
| GUIDE-R02 | Low | Coordinator setup and unsafe-state failures returned status 1, colliding with real child findings and the established invalid-setup status 2. | 0.5.11 | Resolved by returning status 2 for every `MigrationCoordinatorError`, preserving real child status 1 and documenting the distinction; independently closed at `f073132` |
| GUIDE-R03 | Medium | Guided migration resolved baseline and working roots before its controlled error boundary; a self-referential symbolic link in either position returned status 1 with a traceback and absolute-path disclosure. Configuration and native-tool paths could fail similarly only after creating private log state. | 0.5.12 | Resolved by routing all six command-line path roles through a generic path-private setup-status-2 boundary and resolving optional paths before any log directory or lock creation; real symmetric symbolic-link-cycle and injected `OSError`/`RuntimeError` zero-write regressions passed, and independent review accepted exact head `be36189` without findings |
| GUIDE-007 | High | A foreground loop could treat successful previews as authority to run the following mutations, silently collapsing the explicit apply boundary. | 0.6.0 | Resolved by allowing `--run` to dispatch only read and preview modes, returning a normal checkpoint pause before every apply, and retaining `--run-next --apply` as the sole mutation authorization |
| GUIDE-008 | High | Automatic advancement could hide a child's finding or failure behind a later stage result. | 0.6.0 | Resolved by returning every nonzero child status unchanged, recording the attempt without advancement, and dispatching no later child; validation status 1 still requires separate `--accept-status` |
| GUIDE-009 | Medium | A long-lived coordinator could continue after either collection root was replaced between child processes, unlike a fresh invocation that repeats root setup. | 0.6.0 | Resolved by capturing no-follow device-and-inode identities for both declared roots, checking them before every child and again before final sign-off, and stopping path-privately with setup status 2 before another dispatch if either changes |
| GUIDE-010 | Medium | Reloading restart state without retaining the invocation binding could accept a substituted but structurally valid state with different roots, tool version, options, or creation identity between chained children. | 0.6.0 | Resolved by comparing every reloaded state with the initial bound roots, exact tool version, complete coordinator options, and creation timestamp before another child can run |
| GUIDE-R04 | High | Warning-only validation returns status 0, so a loop that stops only on nonzero status can cross visible findings and dispatch later stages without a review opportunity. | 0.6.0 | Resolved by typed stage policy that pauses `--run` after every successful validation, including a real warning-only regression that proves no later child is dispatched |
| GUIDE-R05 | High | A schema-valid restart-state substitution with the same roots, version, options, and creation timestamp could fabricate several successful attempts and jump the loop across decision boundaries. | 0.6.0 | Resolved by requiring each reload to preserve the exact prior attempt prefix and add exactly one status-0 non-apply run attempt for the dispatched stage with `next_stage` advanced by one |
| GUIDE-R06 | Medium | Interactive refusal of a pending status-one validation initially returned 0, hiding the recorded child's real finding status behind an ordinary pause. | 0.6.1 | Resolved after independent review by returning the recorded status 1 until explicit acknowledgement and proving negative or empty input leaves restart state byte-identical |
| GUIDE-R07 | Medium | The first v0.6.1 candidate marked the release as complete before merge, exact-main CI, and tag evidence existed. | 0.6.1 | Resolved after independent review by keeping candidate documentation unreleased until the tag boundary was proven, then reconciling current `main` through the separate post-tag process in ADR 0090 |
| GUIDE-011 | High | Re-parsing human stage logs or repeating expensive analysis for a final synopsis could mistake display text for evidence, couple compatibility to prose, or summarize a later filesystem state. | 0.6.2 | Resolved with strict aggregate child-owned outcome records validated against the exact stage, command, result kind, exit status, and private restart lifecycle; the synopsis performs no media analysis |
| GUIDE-012 | High | A concise report could collapse preview into mutation, simulation into observed proof, potential duplicate storage into reclaimed capacity, or coordinator bookkeeping into deletion authority. | 0.6.2 | Resolved with explicit preview-versus-isolated, simulated-versus-observed, pending-versus-complete, and potential-versus-proven language plus an unconditional non-evidence and no-delete scope statement |
| GUIDE-013 | Medium | Adding private synopsis records to every child command could change standalone behavior or allow malformed, linked, public, nested, mismatched, or substituted outcome files to advance the coordinator. | 0.6.2 | Resolved with an immediate standalone no-outcome path, private no-replace creation outside both collections, descriptor-pinned strict reads, exact schema and accounting checks, and fail-closed coordinator advancement |
| STATE-R01 | High | Independent review proved a resumed coordinator could dispatch the next child after a prior successful outcome reference was removed or made unsafe, because lifecycle parsing allowed a null reference and history was validated only while printing the later synopsis. | 0.6.2 | Resolved by requiring an outcome reference for every status-0 child and reviewed status-1 validation, validating the complete referenced history before every resume action and child dispatch, and proving an unsafe prior outcome leaves the next stage undispatched and state unchanged |
| OUT-R01 | High | Outcome creation checked parent separation by pathname and then opened the leaf by pathname, leaving a parent-substitution race that could redirect the private write; reads likewise lacked a pinned parent boundary. | 0.6.2 | Resolved by opening the outcome parent as a no-follow directory descriptor, rechecking its identity and collection separation, performing leaf reads and exclusive creation relative to that descriptor, validating leaf identity through access, and reproducing parent and leaf substitution refusals |
| CACHE-R01 | Medium | A cold exact-image run labeled byte-identical same-run pixel memoization as persistent cache reuse in the private outcome and human synopsis. | 0.6.2 | Resolved by accounting persistent reuse, fresh computation, same-run memoization, and persisted records separately; a cold byte-identical pair now records zero persistent reuse, three computations, and three persisted records |
| SYN-R01 | Medium | After external quarantine confirmation, the synopsis still described duplicate review bytes as currently reclaimable from the working collection even though the checkpoint required the working `dups` path to be absent. | 0.6.2 | Resolved by presenting the amount as historical review storage isolated before external retention, while retaining the explicit statement that pymo neither inspected external retention nor proved physical capacity reclaimed |
| GUIDE-014 | High | Automatically discovering restart state could select or disclose the wrong collection, while accepting an ambiguous locator could dispatch a child against unintended roots. | 0.6.3 | Resolved by requiring one explicit private state directory and rejecting its combination with positional collections, `--log-dir`, or initialization |
| GUIDE-015 | High | Resume-time option overrides or a shorthand dispatch path could weaken the recorded run binding, bypass a human checkpoint, or avoid strict outcome-history validation. | 0.6.3 | Resolved by recovering roots and options from strict state, accepting only exactly matching option repetitions, and routing every action through the existing checkpoint dispatcher after complete synopsis-history preflight |
| GUIDE-016 | Medium | Making positional roots optional for the resume form could accidentally make incomplete or locator-free legacy invocations appear valid. | 0.6.3 | Resolved by requiring both positional collections whenever `--resume` is absent and returning setup status 2 without creating state or dispatching a child |
| GUIDE-017 | High | Exporting private outcome dictionaries directly could accidentally stabilize internal fields, disclose free-form private diagnostics, or let human and machine summaries disagree. | 0.6.4 | Resolved with one explicit aggregate-field projection shared by schema-1 JSON and the human synopsis; the public contract omits paths, record names, identifiers, timestamps, action entries, and free-form cache issue text |
| GUIDE-018 | High | A nominally read-only report action could create a missing lock or state, race lifecycle or outcome replacement, or emit facts after either collection root changed. | 0.6.4 | Resolved by requiring existing private state and lock, holding the existing exclusive coordinator lock, validating the complete outcome history, and rechecking exact state, report projection, and both collection identities before emission |
| GUIDE-019 | Medium | Normal timestamps, debug logging, progress, or final runtime output could corrupt the JSON stream, while combining report export with a workflow action could create ambiguous authority. | 0.6.4 | Resolved by treating migrate JSON as structured output under every global console flag and rejecting its combination with initialization, advancement, interactive, acknowledgement, quarantine, or apply actions before any persistent write |
| GUIDE-020 | High | A general unattended “yes to all” switch could silently accept changed validation findings or a different mutation plan than the operator intended. | 0.6.5 | Resolved by requiring one ordered authorization per checkpoint, exact aggregate matching, and a versioned digest of each ordered private source/target plan against the validated typed outcome immediately before its transition |
| GUIDE-021 | High | A substituted, edited, linked, public, collection-local, oversized, or version-mismatched policy could grant authority the operator did not supply to the bound run. | 0.6.5 | Resolved with stable no-follow private-file reads, exact byte and identity rechecks, one-link and size limits, collection exclusion, strict schema fields, and exact version/root/options binding before state creation and throughout execution |
| GUIDE-022 | High | Pre-authorization could bypass the preview-before-apply engine, turn simulated preservation into final proof, or treat duplicate review as permission to move or delete content. | 0.6.5 | Resolved by matching applies only to their successful preview outcomes, matching quarantine only to complete simulated evidence while retaining the absent-`dups` human-managed checkpoint, and matching sign-off only to complete ordinary final verification |
| GUIDE-023 | Medium | An unattended loop could hide an unexpected child result or continue after state, outcome, collection identity, or policy changed between stages. | 0.6.5 | Resolved by returning child statuses unchanged, validating every exact transition and complete outcome history, and rechecking saved binding, collection identities, and policy stability before later dispatch or acknowledgement |
| DIGEST-R01 | High | The first v0.6.5 candidate bound organization and rename apply decisions only to paths and derived metadata, so different content substituted at the same path could inherit the reviewed authorization. | 0.6.5 | Resolved after independent review by hashing every planned source through a stable collection-anchored descriptor, including its SHA-256 in the decision digest, carrying its exact state and hash into journal action construction, and rejecting same-path replacement before mutation in both commands |
| POLICY-R02 | Medium | A resumed run could replace its first valid policy with a different valid policy because restart state did not retain policy provenance despite promising the same unchanged policy. | 0.6.5 | Resolved after independent review by binding the first policy payload SHA-256 into private restart state, requiring the identical digest on every unattended resume, and proving a broader substitute policy dispatches no child and leaves bound state unchanged |
| POLICY-R03 | High | The first policy-binding correction omitted the persisted digest from the active operator-binding comparison, so a schema-valid state substitution on a failing child path could replace the digest and let a later policy inherit the run. | 0.6.5 | Superseded by POLICY-R04: the active-loop comparison was added, but its first regression altered only an in-memory state object and did not prove persistence across processes |
| POLICY-R04 | High | The POLICY-R03 regression did not rewrite persisted restart state, leaving that replaceable file as the sole provenance for a later process and allowing a substituted digest plus replacement policy to inherit the run. | 0.6.5 | Resolved after renewed independent review by creating a separate no-replace private binding record for the original policy and run creation fields, cross-checking it at every unattended boundary, and rewriting the real state file in the regression before proving both the current run and later replacement-policy resume stop without another child dispatch |
| POLICY-R05 | High | An existing group- or world-writable log directory let another user replace both the restart state and supposedly create-once binding record, allowing substituted authority to appear internally consistent. | 0.6.5 | Superseded by POLICY-R06: the current candidate requires an owner-private log directory before lock creation and rejects jointly replaced authority after that directory becomes public, but its first sticky-ancestor exception trusted an untrusted parent owner |
| POLICY-R06 | High | The first safe-ancestry correction accepted a writable sticky parent when the current user owned only its child, even though an untrusted sticky-directory owner may remove any child and replace the complete log directory. | 0.6.5 | Resolved after renewed independent review by requiring every ancestry component to be owned by root or the current user and accepting group- or world-writable ancestors only when sticky, with direct differing-owner regressions for both ordinary and sticky parents |

## Visibility-profile review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| VIS-R01 | Medium | The first v0.6.7 candidate forwarded full-profile disclosure options into top-level cache help and enabled debug logging before child help, so `pymo --visibility full cache --help` emitted a timestamped diagnostic and failed instead of printing clean help. | 0.6.7 | Resolved by recognizing child help before logging, suppressing human logging for every child-help projection, forwarding ignored-path disclosure only to cache warm and refresh, and covering cache top-level/status plus ordinary command help with subprocess regressions |

## Retained duplicate disposition review

Independent Terra-medium review accepted exact v0.6.8 implementation head
`c34285f5ce8f0ed70707005bbfaac8eff87019e4` against exact released base
`e69a8e64db2939a6d7be215468c76be9c96f1869` without findings. The reviewer
checked retained-in-place and external-quarantine disposition, strict restart
lifecycle and schema changes, interactive, unattended, and resume behavior,
no-follow duplicate-review-path inspection, path-private report schema 2,
release truth, and documentation consistency. Six focused disposition tests,
61 migration lifecycle/report/unattended tests, Ruff, Black, mypy, and diff
integrity passed in the separate clean detached worktree.

The complete owner gate passed all 615 synthetic and real-FFmpeg tests at 88
percent subprocess-aware coverage plus Ruff, Black, mypy, pre-commit, source
and wheel builds, artifact inspection, and isolated installed-wheel acceptance.
The installed candidate completed a duplicate-bearing retained-in-place
migration, kept the review bytes physically present, reported no pymo storage
reclamation, reached fresh observed complete preservation, and emitted the
documented path-private schema-2 disposition.

Independent post-tag review accepted exact v0.6.8 release-truth head
`5c89af8e9fd64d0ca0c84a8d26e4c7d61a3810bb` against exact release merge
`07b250689332b1cb8d453aa578191bf75a253b5a` without findings. The reviewer
confirmed the five-file documentation-only scope, first-commit ADR 0104
reservation and index, candidate-versus-released wording, PR and workflow
identities, annotated-tag object and peeled commit, collection privacy, and
active immutable-tag ruleset. The locked
documentation/privacy gate and diff-integrity checks passed in the clean
detached review worktree.

Independent Terra-medium review accepted corrected exact v0.6.7 implementation
head `76f79bdb45552ed9451ad77673fd312b0e179b65` against exact released base
`e795fc5eb26488b51be01fe6981895fc07e9f790` without findings. The reviewer
checked the complete CLI and documentation delta, profile/legacy conflict
matrix, fail-before-persistence behavior, structured output, duplicate-summary
and cache-status privacy, migration schema-3 option persistence and resume,
logging-threshold independence, and candidate release truth. It independently
passed all 606 synthetic and real-FFmpeg tests plus Ruff, Black, mypy, focused
CLI tests, direct installed-style child-help cases, and diff integrity in a
clean detached worktree.

The complete owner gate also passed all 606 tests at 88 percent
subprocess-aware coverage, the locked static and pre-commit gates, clean source
and wheel builds, and isolated installed-wheel acceptance. The installed
candidate reproduced full/private/quiet path behavior, exact profile recovery
through migration resume, and clean full-profile cache help. Candidate wheel
SHA-256 is
`8a6f52ac3db2975a41ae601de7c31e6717e635339d5fe40c630fab436ef1a6a8`;
source-distribution SHA-256 is
`dfadd750fc76e885674a895b739b6d0ed29b7398bf4a811b9e52edf1694c0627`.

PR #60 full-platform run `34715221308` passed at final owner head
`d07acffe5befae5f202b61f7d0c3df8bd70d13cb`. The protected merge is
`eac3a94a6d298ea87b56e470f106d7f3bb25746c`; exact-main run `34715467561`
passed before annotated tag `v0.6.7` was created; and tag-triggered release run
`34715686329` passed the mainline, build, tagged-version, and isolated-install
boundaries. Tag object `e489836f597d08398cefb95d4eecc69b9090f23c` peels to the
exact merge. A separate tagged build produced wheel SHA-256
`fad2c9b5fe9e5b57bc42f8dc585c122dc1abc085efe2eb676f0e8813912aefbc` and
source-distribution SHA-256
`fff46b1390ee3fdbcecbea00692c2b3b9fbe0b77594beab69704592fd4bfc641`.
The installed tagged wheel reproduced version 0.6.7, clean profiled help,
full/private/quiet disclosure behavior, and migration profile recovery. ADR
0102 records the separate post-tag release-truth reconciliation without moving
the immutable tag.

Independent post-tag review accepted exact release-truth head
`c7e8d0b6c084c0ea7a8446218824c7ce747d96b5` against exact release merge
`eac3a94a6d298ea87b56e470f106d7f3bb25746c` without findings. The reviewer
confirmed the six-file documentation-only delta, ADR 0102 numbering and index,
current versus historical candidate wording, PR and workflow identifiers,
merge and annotated-tag identities, artifact/version/license and installed
command claims, collection privacy, and the unchanged immutable tag. The
locked pre-commit, CI-classifier, and diff-integrity checks passed in the clean
detached review worktree.

Independent Terra-medium review accepted exact v0.6.6 implementation head
`d7bb6931a55fde0bd3164feefa74e0e64aa072c4` without findings. After the owner
added explicit help for the new global and migration logging selectors, renewed
review accepted corrected exact head
`70e4096d26cae1a95a3c686173008b1cfbc60260` without findings. The reviewer
checked independent console and file thresholds, legacy verbose and quiet
compatibility, structured-output purity, explicit-log leaf safety and append
behavior, schema-3 migration state and resume propagation, unattended-policy
binding, and unchanged disclosure and authority boundaries. Eight focused
tests plus Ruff, Black, mypy, and diff-integrity checks passed in the separate
clean detached review worktree. The complete owner gate passed all 591
synthetic and real-FFmpeg tests at 88 percent subprocess-aware coverage plus
the locked static and pre-commit gates.

Renewed independent review accepted the final review-ledger-only v0.6.6 owner
head `00c852264f0aa89c4e9bbc6d111413f9cb7c7278` without findings and confirmed
that it accurately records the earlier exact-SHA reviews. PR #58 full-platform
run `34711419627` passed at that exact head. The protected merge is
`75bf41788297fc48570952d675f4af3e1d9ce8dd`; exact-main run `34711660008`
passed before annotated tag `v0.6.6` was created; and tag-triggered release run
`34711926429` passed the mainline, build, tagged-version, and isolated-install
boundaries. A separate tagged build and installed-command check reproduced
version 0.6.6, safe distribution members, exact packaged-license identity,
private diagnostic-file creation, and independent console/file thresholds.

Independent post-tag review rejected initial v0.6.6 release-truth head
`e0ed45ed20f945ccca66e4fd05aab771cbd8ff74` with one P2: a later handoff
paragraph still called the now-released version a candidate. The owner
corrected the stale wording at `48b1c65b424483a652c00b6ff4534746d120ab1e`.
Renewed review accepted that exact SHA without findings after rechecking the
complete six-file delta, hosted and tagged evidence, reproduced artifact
hashes, privacy boundary, ADR ordering, release-status sweep, diff integrity,
and the complete locked documentation gate.

Independent Terra-medium review accepted exact v0.6.5 implementation head
`a001bbe` without findings after rejecting earlier digest and policy-binding
candidates. The reviewer reproduced descriptor-bound organization and rename,
real persisted-state substitution, replacement-policy resume rejection,
owner-private directory enforcement, jointly replaced authority rejection,
partial-initialization recovery, direct ordinary and sticky cross-owner
ancestry rejection, and successful use beneath the real root-owned sticky
`/private/tmp` boundary. Ruff, Black, mypy, diff integrity, focused tests, and
all 585 synthetic and real-FFmpeg tests at 88 percent subprocess-aware
coverage passed in the separate clean detached review worktree. A renewed
review found no issues in the final review-ledger-only owner delta at
`784f05c1f86075c33137900c771e1388949589d2`.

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
The iMac command reports `pymo 0.6.5`. ADR 0098 records the separate post-tag
release-truth reconciliation.

Post-tag acceptance used the tagged installed command on two retained real
working-copy trials: one routine and one containing reviewed validation
findings plus exact image and video duplicates. Fresh exact-path clones were
run from separately reviewed policies. The routine case completed and signed
off in one invocation; the complex case crossed only matching authorized
checkpoints, stopped at the external-`dups` boundary, and completed after the
intact review tree was moved and the same policy resumed. Both schema-1 reports
recorded complete observed preservation and human sign-off. Independent
SHA-256 inventories matched each final working namespace to its reviewed
policy-source result by relative path and content instance, and did the same
for the complex case's retained review tree. A group-writable mount ancestry
was rejected for private authority storage as designed; owner-private storage
below trusted ancestry succeeded. Detailed collection evidence remains private.

Independent post-tag review rejected initial documentation head `d7845cd`
with DOC-R02 because the canonical ADR index stopped at 0096. The owner added
ordered entries for ADRs 0097 and 0098. Renewed review accepted corrected exact
head `368c876` without findings after checking the full documentation-only
range, release evidence, privacy language, ADR links, diff integrity, and the
locked pre-commit gate. This review-record-only final delta requires renewed
exact-head review before publication.

Renewed independent review accepted exact v0.6.2 owner head `2fdcfed` without
findings after reproducing the closures of STATE-R01, OUT-R01, CACHE-R01, and
SYN-R01 from a separate detached worktree. PR #50 and exact-main full-platform
quality gates passed before annotated tag `v0.6.2` was created at merge
`147b0e7`; its tag-triggered build and isolated install also passed. ADR 0092
records the separate post-tag release-truth reconciliation.

Independent Terra-medium review accepted exact v0.6.3 implementation head
`8ff9b40` without findings from a separate clean detached worktree. The
reviewer verified the explicit locator and legacy forms, option and root
recovery, version, lifecycle and outcome preflight, every existing action
boundary, path-private unsafe-state handling, and no resume-specific
parent-substitution regression. All 538 tests, including real FFmpeg coverage,
passed in reviewer partitions at 88 percent combined coverage; Ruff, Black,
mypy, pre-commit, and package builds also passed. A renewed review found no
issues in the final review-ledger-only owner delta at `c468432`.

PR #52 run `34661469979` and exact-main run `34661753796` passed Ubuntu,
pinned Fedora 42, macOS, and the unconditional quality gate. The protected
merge produced `564d6cbe7d6486923e857b49804824cc77fb3150`. Annotated tag
`v0.6.3` has object `35291a0768f2bb52ac32446424a0cc0e45b9622c`, peels to that
exact merge, and release run `34662104080` passed its mainline, tagged-build,
version, and isolated-install checks. An independent tagged build produced
wheel SHA-256
`31b9fb0d3e4ac6efbfed64549e20851dd277a81d3b010f0c775d9d00cac64be3`
and source-distribution SHA-256
`a12b47674a0fe77b1c0d617f91311456ea2338116c8933366ffc26a8164e0021`.
The installed tagged wheel resumed a synthetic run using only its private state
directory, recovered saved options and roots, ran three stages, and paused at
validation review. The iMac's uv-managed command reports `pymo 0.6.3`. ADR
0094 records the separate post-tag release-truth reconciliation.

Independent Terra-medium review accepted exact v0.6.4 implementation head
`5288f06d93ed4bb3820d3306d6f2dce10e331a00` without findings. The owner then
added stricter early rejection of both path-disclosure flags and allowlisted
every finding code admitted to public schema 1. Renewed review accepted exact
corrected head `383165e4fd04d1c087647de8536ba4cf2fb01725` without findings from
the same separate clean detached worktree. The reviewer verified the complete
base range, the five-file correction delta, deterministic structured output,
existing-lock zero-write behavior, lifecycle/outcome/root rechecks, the human
synopsis projection, documentation truth, and path-private failures. The owner
gate passed all 555 tests at 88 percent subprocess-aware coverage plus Ruff,
Black, mypy, pre-commit, clean builds, and isolated installed-wheel acceptance.
A final renewed review accepted the ledger-only exact owner head `7c6dcea`
without findings and independently reproduced all 555 tests at 88 percent
coverage.

PR #54 run `34665569792` and exact-main run `34665786636` passed Ubuntu,
pinned Fedora 42, macOS, and the unconditional quality gate. The protected
merge produced `df50fcc1bf38150f4752b35d4baff1a07b02cdb6`. Annotated tag
`v0.6.4` has object `b5f814db5441d49e3ccbe73f6c345cf5bbfa7013`, peels to that
exact merge, and release run `34666044549` passed mainline, tagged-build,
version, and isolated-install checks. An independent tagged build produced
wheel SHA-256
`5032faeccbfcb2737061887bcb6d3a2ba4c28016f4da8c571e1bb3f350a3b9f6`
and source-distribution SHA-256
`409ba4d853a0b91d29ae5b9414647446c40c4d0d6ad26fbdc7738bd6ae022e6d`.
Installed-wheel acceptance completed all 24 empty synthetic stages, emitted an
observed complete schema-1 report identically through both locators, and
rejected path disclosure before JSON output. The iMac command reports
`pymo 0.6.4`. ADR 0096 records the separate post-tag release-truth
reconciliation.

Independent Terra-medium review accepted exact release-truth candidate
`9617cd3f6874df108d5ce5d7df349edf89c56e12` without findings. It verified the
six-file documentation-only range, first-commit ADR reservation, release date
and status, hosted evidence, local and remote annotated-tag identity, absence
of private collection data, complete pre-commit gate, and clean detached
reviewer worktree.

## Scan review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| SCAN-001 | Low | Scan counted non-canonical media names but suppressed rename advice whenever organization was also needed, even though it continued to show later duplicate-finder recommendations. | 0.3.5 | Resolved in ADR 0040 |
| SCAN-002 | Medium | Scan does not pass an error callback to recursive traversal, so an unreadable or corrupt subtree can be silently omitted while the inventory appears complete even though validation reports the equivalent failure. | 0.4.0 | Resolved in ADR 0058 |
| SCAN-003 | Low | Scan's ordered recommendations omit report-only validation, allowing organization and renaming advice to precede an explicit health check in a preservation-first workflow. | 0.4.0 | Resolved in ADR 0058 |

## Filesystem discovery findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| DISC-001 | High | Organizer and renamer planning, organizer verification, and action-log undo snapshots can consume an `os.walk` traversal without an error callback, allowing an unreadable subtree to be mistaken for a complete namespace. Flat duplicate discovery also exposes raw enumeration failures instead of a consistent no-state failure boundary. | 0.4.1 | Resolved in ADR 0059 |
| DISC-002 | High | A corrupt filesystem can return a name from directory enumeration and then return `ENOENT` for that same name. `Path.is_file()`, `is_dir()`, and `is_symlink()` suppress these metadata failures as false, so v0.4.1 traversal completeness can still omit a ghost entry from mutation and undo plans. | 0.4.2 | Resolved in ADR 0060 |

## Migration-verification review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| MIG-001 | High | Comparing paths, names, file counts, or total bytes cannot prove preservation after organization, renaming, or duplicate reduction. | 0.5.0 | Resolved with directional complete-file SHA-256 plus length identities |
| MIG-002 | High | Silently omitted source traversal, entry, read, or change failures could turn incomplete filesystem evidence into a false successful migration verdict. | 0.5.0 | Resolved with explicit incomplete evidence and an `unproven` verdict |
| MIG-003 | High | Reusing a historical hash by metadata identity alone cannot prove that the current source bytes remain readable for preservation sign-off. | 0.5.0 | Resolved with fresh stable-descriptor reads for both inventories |
| MIG-004 | Medium | Treating every reduced duplicate copy as missing data would conflate multiplicity with unique-content preservation. | 0.5.0 | Resolved by separate unique coverage and reduced/added copy accounting |
| MIG-005 | Medium | A missing source identity is not definitely absent when destination traversal or reads were incomplete; the candidate representative may be hidden by the failure. | 0.5.0 | Resolved by distinguishing `incomplete` from `unproven` based on destination evidence |
| MIG-006 | Medium | Difference reports can expose two absolute roots and private filenames, doubling the privacy surface of a normal collection command. | 0.5.0 | Resolved with aggregate defaults, root-free JSON, and explicit relative-path opt-ins |
| MIG-007 | Medium | Identical or nested roots let one inventory consume the other and make a directional comparison misleading. | 0.5.0 | Resolved by rejecting same and ancestor/descendant roots before discovery |
| MIG-008 | Low | Pymo cache, configuration, lock, staging, and action-history bytes are tool state rather than media-preservation content. | 0.5.0 | Resolved with counted, zero-read tool-state exclusion in the declared schema-1 scope |
| MIG-009 | High | Treating a metadata-varied image as byte-preserved would hide the loss of its original metadata, encoding, container, and file bytes. | 0.5.1 | Resolved with a separate exact displayed-image layer that leaves the byte verdict unchanged |
| MIG-010 | High | Similar-looking, animated, multi-page, unsafe, unsupported, unreadable, or changing images must not satisfy a deterministic content-preservation claim. | 0.5.1 | Resolved with the existing conservative single-image exact-RGBA algorithm and explicit unproven evidence |
| MIG-011 | Medium | Decoding only destination byte identities absent from the source misses a valid case where one retained source variant represents another removed metadata variant by pixels. | 0.5.1 | Resolved by inspecting one representative of every eligible destination byte identity |
| MIG-012 | Medium | Copying the displayed-pixel algorithm into migration code would allow duplicate and preservation semantics to drift. | 0.5.1 | Resolved by a shared versioned `image_content.py` normalization boundary |
| MIG-013 | Medium | A destination image decode failure can hide a representative for otherwise missing source pixels. | 0.5.1 | Resolved with an unproven image-layer verdict whenever an unmatched source pixel identity coexists with incomplete destination image evidence |
| MIG-014 | High | Treating a remuxed video as byte-preserved would hide loss of its source container, metadata, codec bitstream, and complete file bytes. | 0.5.2 | Resolved with a separate strict decoded-playback layer that leaves the byte verdict unchanged |
| MIG-015 | High | Recompressed, different-audio/timing, cropped, watermarked, ambiguous-stream, HDR/high-bit-depth, unreadable, or changing videos must not satisfy deterministic playback preservation. | 0.5.2 | Resolved by sharing the existing conservative `exact-playback-v2` probe and full-decode contract |
| MIG-016 | Medium | Fingerprinting every destination video wastes full decodes when normalized structure already proves it cannot match any source playback candidate. | 0.5.2 | Resolved by probing unique streams first and decoding only structurally relevant destination identities |
| MIG-017 | Medium | Copying probe and fingerprint logic into migration would let duplicate and preservation semantics drift. | 0.5.2 | Resolved with a shared `video_content.py` primitive boundary and independent domain policy |
| MIG-018 | Medium | A failed relevant destination video probe or decode can hide a playback representative. | 0.5.2 | Resolved with an unproven video-layer verdict whenever unmatched source playback coexists with incomplete destination video evidence |
| MIG-019 | High | Leaving command status tied to byte coverage cannot safely recognize an exact supported image transformation or video remux as content-preserved. | 0.5.3 | Resolved with an explicit layered final verdict that retains the byte result separately |
| MIG-020 | High | Reopening only previously hashed files cannot detect a new entry or directory namespace change during long media decoding. | 0.5.3 | Resolved by a fresh final discovery plus exact file-state, directory, category, and root-identity comparison |
| MIG-021 | High | Recognized source media without a supported deterministic equivalence path could otherwise be reported as definitely missing instead of unproven. | 0.5.3 | Resolved with explicit unsupported-media accounting and an unproven final disposition |
| MIG-022 | Medium | A complete collection-level result could be misread as whole-device recovery or an automatic deletion instruction. | 0.5.3 | Resolved with a named namespace-visible contract, exclusion counts, and human-signoff-only disposition |
| MIG-R01 | Medium | Standalone `verify-migration` compares resolved roots lexically, so one physical directory reached through case or Unicode aliases can produce a vacuous complete result eligible for human sign-off. The command is report-only, and the v0.5.11 guided coordinator rejects the pair before dispatch. | 0.5.12 | Resolved in ADR 0085 with a shared no-follow filesystem-identity ancestry boundary plus alias, case-sensitive-distinct, nesting, fail-closed, privacy, and zero-write regressions; independently accepted without findings at `27227e1` |
| MIG-R02 | Medium | Standalone `verify-migration` resolves both command-line roots before its controlled identity-error boundary, so a self-referential symbolic link or another resolution failure can escape as status 1 with a traceback and absolute-path disclosure. | 0.5.12 | Resolved by catching `OSError` and `RuntimeError` for both root resolutions and adding real source/destination symbolic-link-cycle plus symmetric injected-error privacy and zero-write regressions; independent review accepted exact head `be36189` without findings |
| MIG-R03 | Medium | The shared required-root comparison discarded the initial endpoint identities and reused a permissive ancestry helper, so a root that disappeared or changed identity during a later observation could be treated as merely non-ancestral and allow a false complete migration result. | 0.5.12 | Resolved by retaining and comparing both initial identities, using a strict existing-root ancestry walk, and revalidating both endpoints after both walks; real disappearance and replacement races cover each endpoint during ancestry and final revalidation, and independent review accepted exact head `be36189` without findings |

## Release-documentation review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| DOC-R01 | Medium | Current documentation continued to describe v0.5.12 as an unreleased candidate with review and release work pending after its independently accepted implementation, protected merge, exact-main checks, annotated tag, release checks, and installed-artifact verification had completed. | 0.5.13 | Resolved by an authoritative current-document sweep that records v0.5.12 and v0.5.13 as released, preserves the exact historical release evidence, and changes no product behavior |
| DOC-R02 | Medium | The first v0.6.5 post-tag reconciliation added ADR 0098 while the canonical ADR index still ended at 0096, leaving both the product decision in ADR 0097 and its release-truth decision undiscoverable from the index. | 0.6.5 | Resolved after independent review by adding ordered canonical index entries for ADRs 0097 and 0098; renewed review accepted corrected exact head `368c876` without findings |

## CI portability findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| CI-001 | Medium | Descriptor-backed classification supplied `/dev/fd/N` as a filename. BSD `file` followed it to content, while GNU `file` classified the descriptor link/device itself, causing Linux media misclassification. | 0.3.6 | Resolved in ADR 0043 |
| CI-002 | Medium | The exact-video integration fixture assumed an MP4-to-Matroska stream copy preserves canonical playback across FFmpeg releases, but container timestamp behavior can legitimately differ. | 0.3.6 | Resolved with a metadata-only, non-byte-identical stream-copy fixture |
| CI-003 | Low | Container checkout marked the worktree safe only in the action's temporary home, so Fedora pre-commit could not invoke Git afterward. | 0.3.6 | Resolved by persisting the isolated worktree trust entry |
| CI-004 | Medium | Real-media tests generated H.264 with `libx264`, an encoder intentionally absent from Fedora's official free FFmpeg build even though the product only requires decoding. | 0.3.6 | Resolved by generating synthetic fixtures with FFmpeg's native `mpeg4` encoder |
| CI-005 | Low | Branch, pull-request, mainline, and tag triggers repeated the complete three-platform matrix for the same private-repository release. | 0.3.7 | Resolved in ADR 0044 |
| CI-006 | Medium | GitHub Free does not expose branch protection or rulesets for a private repository, so `main` cannot yet reject force pushes, deletion, unchecked direct pushes, or unresolved pull-request conversations at the server boundary. | 0.3.9 | Accepted with an explicit activation prerequisite in ADR 0046 |
| CI-007 | High | Classification treated a filename MIME guess as a content signature whenever the signature utility was unavailable or failed for one file, so on a platform whose MIME database maps a configured video extension to a non-video type, genuine media was reported as a naming mismatch and never validated. macOS and Fedora agreed with the extension and passed; Ubuntu did not, and a configured extension whose guess is neither a video type nor a generic type failed the same way on every platform. | 0.5.5 | Resolved by taking configured image and video extensions before any filename guess is interpreted, and by forcing a non-video guess in the boundary tests so they hold independently of the platform database |
| CI-008 | High | A probe-score-100-only container rule depended on FFmpeg version: local FFmpeg 9 assigned 100 to a short valid MPEG transport stream, while the macOS, Ubuntu, and Fedora integration builds assigned 50, suppressing a real mismatch on all release platforms. Raw MPEG video also scored 51 and would be falsely accused under a generic MPEG extension if the boundary alone were relaxed. | 0.5.6 | Resolved by using the extensionless content-score range 50 through 100, accepting both program and raw MPEG families for generic MPEG extensions, and exercising the same descriptor path on all three platforms |
| CI-009 | High | The unshipped private-minute v0.5.8 draft used trigger-level path filters for pull requests even though a future ruleset needs one stable required check. A filtered required workflow can remain pending, GitHub diff limits can misclassify a large change, and making macOS manual would discard automatic platform evidence after public standard runners remove the minute constraint. | 0.5.8 | Resolved in the versioned workflow with a trusted exact-commit classifier that fails closed, an unconditional `quality-gate`, lightweight documentation work, and automatic three-platform work for executable changes; live trigger results remain an activation proof rather than an implementation assumption |
| CI-010 | Medium | A public transition without a root license, package license metadata, structured privacy-conscious issues, private security reporting, external-workflow approval, and verified branch/tag rules would expose the repository without its intended legal and governance boundaries. | 0.5.8 | Resolved through the accepted controlled bootstrap: the history/metadata/log audit passed, issue intake stayed closed, visibility changed while Actions was disabled, no-bypass branch and immutable-tag rules plus conservative Actions and external-approval settings were installed and verified before workflows ran, and Apache-2.0, SPDX metadata, contribution terms, issue forms, and `SECURITY.md` land in the versioned release; issues and private reporting remain closed until those files reach `main` |

## Exact-media review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| DUP-001 | High | The exact-video finder checked file state around pathname-based classifier, hash, ffprobe, and FFmpeg opens, but a concurrent link swap could still redirect a transient content read outside the collection. | 0.3.8 | Resolved in ADR 0045 |
| DUP-002 | High | The exact-image finder checked state around a pathname-based Pillow open, leaving the equivalent transient path-redirection window. | 0.3.10 | Resolved in ADR 0047 |

## Derived-cache review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| CACHE-001 | High | Cache reads checked and resolved the public pathname before giving it to SQLite, so a concurrent link substitution could redirect a transient read outside the collection. | 0.3.11 | Resolved in ADR 0048 |
| CACHE-002 | High | Cache writes use check-then-open pathname access without a dedicated inter-process lock or atomic publication, allowing path substitution, racing updates, and an interrupted update to affect the public cache directly. | 0.3.12 | Resolved in ADR 0049 |
| CACHE-003 | Low | Video-cache output calls every absent record a miss and promises incremental updates without saying how many fingerprints were successfully persisted; `--no-cache` is mixed into the same hit/miss sentence. | 0.3.16 | Resolved in ADR 0053 |
| CACHE-004 | Medium | Shared-schema creation used `executescript()` inside legacy migration even though that API may commit a pending transaction before executing, weakening the cache service's all-or-nothing migration guarantee. | 0.4.3 | Resolved with transaction-preserving statements and rollback regression coverage |
| CACHE-005 | Low | Schema signatures were stored as several module globals despite the project's rule that assigned constants represent durable persisted identifiers only. | 0.4.3 | Resolved by constructing validation signatures locally; only persisted cache identifiers remain constants |
| CACHE-006 | Medium | The existing coordinated cache reader creates the persistent lock when absent, so reusing it for status would violate a zero-write inspection contract. | 0.4.4 | Resolved with a descriptor-pinned read-only snapshot that creates no lock or other state |
| CACHE-007 | Medium | A cached relative observation containing a symbolic-link parent could redirect a metadata freshness check outside the selected collection. | 0.4.4 | Resolved with collection-anchored no-follow descriptor traversal |
| CACHE-008 | Low | Cache status composed independently validating readers and therefore rescanned every current cache row three times before reporting it. | 0.4.4 | Resolved with one validated aggregate snapshot read |
| CACHE-009 | High | Generalizing the video-cache reader to an external directory initially retained a pinned safe read but omitted the final public-entry identity check, allowing a concurrent replacement to go unreported. | 0.4.5 | Resolved by rechecking the locked public entry after the SQLite read and retaining the path-swap regression |
| CACHE-010 | Medium | Two simultaneous writers creating a previously absent cache lock can race on macOS and make one writer fail with `ENOENT` instead of serializing. | 0.4.6 | Resolved with a pinned exclusive-create-or-open sequence and concurrent first-writer regression coverage |
| CACHE-011 | Medium | Cache status checked every observation's relative path against the selected collection without interpreting its scope, so a multi-collection external cache could misreport another collection's coincidentally matching path as current. | 0.4.6 | Resolved by requiring the path-private root identity scope before an observation can be current |
| CACHE-012 | Low | Publishing one whole-file observation per video would serialize, validate, sync, and atomically replace the complete cache for every inspected file, adding avoidable storage latency. | 0.4.6 | Resolved with validated configurable batches that retain incremental interruption recovery |
| CACHE-013 | Low | Exact-video reruns reused stable whole-file hashes but still invoked ffprobe for every file even when the same normalized structure had already been established under the same tool runtime. | 0.4.8 | Resolved with strict content/algorithm/runtime-keyed probe evidence |
| CACHE-014 | Medium | Probe reuse needs a field-exact payload validator; accepting merely valid JSON could let malformed dimensions, timing, or audio shape enter exact-video candidate grouping. | 0.4.8 | Resolved with strict typed payload decoding and fail-closed status/consumer tests |
| CACHE-015 | Low | Publishing hashes and probes through separate staged replacements would double durable cache publication work and allow one inspection batch to become only partially represented between updates. | 0.4.8 | Resolved with one combined atomic batch transaction |
| CACHE-016 | Low | A pre-hash “probes required” estimate would be false when a newly added path hashes to content whose probe is already cached. | 0.4.8 | Resolved by reporting compatible records at lookup and observed reused/computed counts after inspection |
| CACHE-017 | Low | Exact-image reruns decoded every unchanged image through Pillow even after the same displayed pixels had been established for the same bytes and runtime. | 0.4.9 | Resolved with content/algorithm/Pillow-runtime-keyed pixel evidence |
| CACHE-018 | High | A displayed-pixel group derived from a reused byte hash must not authorize mutation solely from disposable cache state. | 0.4.9 | Resolved by descriptor-pinned byte recomputation before any image apply state is created |
| CACHE-019 | Medium | Image-cache payloads, external target selection, and complete cache opt-out needed the same fail-closed and no-local-write boundaries as video evidence. | 0.4.9 | Resolved with strict payload validation plus external and `--no-cache` regressions |
| CACHE-020 | Medium | Exact-image inspection and duplicate grouping were one operation, so image cache warming would either duplicate analysis policy or perform work outside its stated cache-only contract. | 0.4.10 | Resolved by separating reusable inspection/publication from grouping while retaining the finder wrapper |
| CACHE-021 | Medium | A combined image/video warm could publish image evidence before discovering an invalid video layout or missing native tool, leaving state from a setup-invalid request. | 0.4.10 | Resolved with complete selected-layout, discovery, and native-tool preflight before the first cache write |
| CACHE-022 | Low | Generalized warming needed selector-specific option validation, privacy, external-cache, empty-input, and no-mutation tests rather than assuming the video-only guarantees transferred automatically. | 0.4.10 | Resolved with explicit selector contracts and focused integration coverage |
| CACHE-023 | Medium | Warming intentionally reuses compatible evidence, so it cannot prove that a selected derived record was recomputed after a tool/runtime concern or deliberate audit request. | 0.4.13 | Resolved with explicit image, video, standard-validation, and full-validation refresh targets that bypass reusable selected evidence |
| CACHE-024 | Medium | A targeted refresh implemented as cache deletion would discard unrelated algorithms, profiles, runtimes, collection scopes, or media evidence and weaken resumability. | 0.4.13 | Resolved by atomic selected-key upserts with unrelated-record retention coverage |
| CACHE-025 | Low | Reusing the validation cache-assisted mode for refresh would silently preserve old health rather than recording a current check. | 0.4.13 | Resolved by routing both validation refresh targets through the always-fresh validation path |
| CACHE-026 | High | Validation evidence is keyed by content, profile, context, algorithm, and runtime, and none of those encode the validation logic itself, so adding a finding leaves prior evidence a valid hit and the new finding unreported under explicit reuse. Advancing the algorithm identifier alone does not fix it: targeted validation refresh runs through the ordinary validation entry point, which preflights the cache before doing fresh work, so every stored record becomes unusable and refresh exits before it can republish. | 0.5.6 | Resolved by recognizing version-1 algorithms as structurally valid but stale and non-reusable, reporting them as stale, and publishing version-2 records through standard/full refresh while preserving historical and unrelated evidence |

## Checksum-read review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| SCAN-004 | High | Checksum scan opened a pathname between state checks, allowing a transient parent or file substitution to redirect content reads outside the collection before the later change was noticed. | 0.4.6 | Resolved by hashing through the collection-anchored stable no-follow descriptor boundary |

## Package architecture review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| ARCH-001 | Low | Cache schema, publication, observation policy, status, warming, and command-dispatch modules shared one derived-state lifecycle but were scattered across the package root without a discoverable subsystem boundary. | 0.4.7 | Resolved in ADR 0065 |
| ARCH-002 | Low | Splitting modules by size alone would create new interfaces across cohesive action-journal and exact-media invariants without improving dependency direction or ownership. | 0.4.7 | Accepted and documented in ADR 0065 with explicit future extraction criteria |
| ARCH-003 | Low | Scan, validation, rename, duplicate analysis, and cache warming imported media classification from the organizer command, giving shared policy misleading command ownership. | 0.4.7 | Resolved by the shared classification foundation in ADR 0065 |
| ARCH-004 | Low | Writable cache paths and complete descriptor hashing were implemented under the video duplicate command even though image and video producers share both policies. | 0.4.9 | Resolved by shared cache target and hash primitives in ADR 0068 |
| ARCH-005 | Low | A finding description intended only for display was introduced as a module-level constant in validation, although module constants are reserved for explicit on-disk compatibility identifiers such as schema and algorithm versions, so the reserved set no longer described what it contained. | 0.5.5 | Resolved by inlining the description at its two report sites, matching every neighbouring finding description |

## Progress and timing review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| PROG-001 | Low | Exact-video fingerprinting forces a completed-work progress row after every candidate, producing hundreds of rows on large collections and an immediate extra row after a heartbeat even when the configured interval is not due. | 0.3.13 | Resolved in ADR 0050 |
| PROG-002 | Low | A long-item heartbeat reuses the completed-work formatter, so it repeats stale throughput and a volatile ETA while no additional work has completed; ETA also appears after only one observation. | 0.3.14 | Resolved in ADR 0051 |
| PROG-003 | Low | The CLI reports only whole-command runtime, so an expensive exact-video run does not reveal whether discovery, probing, fingerprinting, planning, mutation, or verification consumed the time. | 0.3.15 | Resolved in ADR 0052 |

## Output privacy review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| OUT-001 | Low | Duplicate-finder previews always print collection paths, filenames, per-group plans, and skipped-file details, leaving no concise aggregate mode for private logs or quick status checks. | 0.3.17 | Resolved in ADR 0054 |
| OUT-002 | Low | Wall-clock correlation required an opt-in flag, so ordinary long-running console records lacked timestamps even though elapsed and stage durations were available. | 0.3.18 | Resolved in ADR 0055 |
| OUT-003 | Low | Help and argument errors raised by a dispatched command parser were followed by the outer CLI's timestamped stopped-runtime message. | 0.4.4 | Resolved by recognizing parser exits and leaving their output plain |
| OUT-004 | Medium | Global configuration options were inserted before nested cache arguments, which would make the cache dispatcher parse an option where it required the action verb. | 0.4.5 | Resolved by forwarding applicable global options immediately after the `warm` action and retaining status-option refusal |
| OUT-005 | Low | The first nested cache dispatcher exposed a generic implementation-oriented remainder positional in top-level help instead of describing the supported operations. | 0.4.5 | Resolved with documented `status` and `warm` subparsers that delegate their own detailed help |

## Documentation review findings

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| DOC-001 | Low | The roadmap claimed released rows were removed even though it retained the stabilization ledger, while the README still described the completed validation review as future work. | 0.3.19 | Resolved in ADR 0056 |
| DOC-002 | Medium | The planning records described a local content signature as authoritative for transport-stream extensions and carried the configuration-versus-policy question as open, after measurement established that those extensions are already packaged video extensions and that the signature utility misses common encoder output. | 0.5.4 | Resolved |
| DOC-003 | Medium | The coordination decision's ADR-number rule could not prevent the collision it described, because two branches can independently select the same next free number and each believe it holds the claim. It also defined no arbitration for a disagreement between reviewers and did not say which branch receives review-ledger changes. | 0.5.4 | Resolved in ADR 0077 |
| DOC-004 | Low | The tool-specific entry point retained a reading list and named the coordination conventions while the coordination decision required it to state no rule of its own, so the contract and its implementation disagreed. | 0.5.4 | Resolved in ADR 0077 |
| DOC-005 | Low | The promoted roadmap row and the research record promised reuse of the existing extension/content finding code for container-family mismatches, while the accepted design used a distinct code, leaving the tracked records inconsistent with the accepted plan. | 0.5.4 | Resolved |
| DOC-006 | Medium | The 0.5.5 records claimed more than the release implemented or proved: the authoritative instruction file said no native tool is invoked when a native utility makes the very determination, the roadmap marked the row released while still describing it as planned work, the decision record asserted that damaged media always retains a media or generic signature, the changelog claimed picture-extension coverage that no fixture provided, and the research record still presented the shipped behavior as scheduled work and an open question. | 0.5.5 | Resolved by narrowing each claim to what was implemented and measured, recording the epistemic limit on severely damaged media, adding the missing non-media picture-extension fixture, and closing the decided research question |
| DOC-007 | Medium | The 0.5.6 roadmap attributed raw elementary-stream protection to the probe-confidence gate even though measured evidence passed that gate and the packaged generic-MPEG family mapping supplied the protection. | 0.5.6 | Resolved by crediting the confidence gate only with suppressing weak evidence and the family map with accepting raw and program MPEG streams |
| DOC-008 | Low | The research quick-reference table grouped `.vob` with generic MPEG extensions even though the packaged policy accepts `mpegvideo` only for `.mpe`, `.mpeg`, and `.mpg`. | 0.5.6 | Resolved by splitting the table rows to match the packaged family map |
| DOC-009 | Low | The architecture-decision directory used the singular name `docs/adr/` even though it contains and indexes a plural set of decision records. | 0.5.7 | Resolved by moving the complete set to `docs/adrs/` and updating every tracked link and current path reference |
| DOC-010 | High | Initial ADR 0108 proposed exporting complete target authority from a reviewed run at a different root while also forbidding authority transfer across changed roots and acknowledging that later mutation-dependent evidence cannot come from a pure preview, leaving the promised one-command path unsatisfiable. | 0.7.1 roadmap | Resolved by requiring one complete target-local, zero-media-mutation plan that composes deterministic namespace transitions, derives every later expectation from the target's descriptor-pinned bytes, stops when a stage cannot be modeled safely, and remains non-authoritative until separately accepted. |

## Review waivers and follow-up debt

| Release | Waiver | Follow-up debt | Status |
| --- | --- | --- | --- |
| 0.5.7 | The maintainer waived the independent Claude review on 2026-08-29 because the release changes documentation paths and repository-local ignore boundaries only. | The next completed adversarial release review must recheck the move-only ADR diff, tracked path references, and private-state ignore boundary. | Resolved during the 0.5.8 adoption review: unchanged ADR blobs remain exact renames, intentional path-reference edits account for the modified coordination record and index, tracked references use `docs/adrs/`, both private roots are anchored in `.gitignore`, and neither root is tracked |

## Release groups

- `0.2.2`: establish ADRs and the locked Ruff, Black, mypy, pre-commit, and
  coverage-aware test-quality baseline; document the actual platform boundary.
- `0.2.3`: harden append-only journal grammar, stable file identity, path
  component checks, and post-operation verification.
- `0.2.4`: make exact-media analysis stable under changes and make corrupt or
  malformed image, video, and cache inputs fail or skip conservatively.
- `0.2.5`: correct changing-file scan reports and interruption behavior.
- `0.2.6`: split high-risk orchestration into testable stages and consolidate
  duplicate utilities without changing command behavior.
- `0.3.0`: add report-only validation after all preceding findings are closed or
  explicitly accepted in an ADR.
- `0.3.1`: preserve path privacy, surface incomplete traversal, minimize native
  tool output, and make changed-file findings supersede decoder conclusions.
- `0.3.2`: split validation discovery, stream policy, execution options, and
  report options into typed, independently reviewable stages.
- `0.3.3`: pin classification and decoder reads to stable, descriptor-relative,
  no-follow file handles beneath the collection root.
- `0.3.4`: separate durable research, roadmap, shipped behavior, review, and
  decision records under an indexed documentation tree.
- `0.3.5`: report the complete ordered scan action plan when both organization
  and deterministic renaming are applicable.
- `0.3.6`: reproduce the locked release gate in CI, use short-lived branches,
  and make descriptor-backed content classification portable to GNU `file`.
- `0.3.7`: retain pre-merge and post-merge platform evidence while eliminating
  redundant private-repository branch and tag runs.
- `0.3.8`: pin all exact-video content reads to stable no-follow descriptors.
- `0.3.9`: record the unavailable private-Free protection boundary and the
  exact `main` ruleset to activate when the repository becomes eligible.
- `0.3.10`: pin exact-image pixel decoding to stable no-follow descriptors.
- `0.3.11`: pin SQLite cache reads to a stable no-follow collection descriptor.
- `0.3.12`: serialize cache access and atomically publish complete, validated,
  durable cache replacements without writing through the public pathname.
- `0.3.13`: replace forced per-item completion rows with stable count milestones,
  due interval reports, and one final completed-work row.
- `0.3.14`: separate active-item heartbeat facts from completed-work estimates
  and require three completed observations before projecting an ETA.
- `0.3.15`: retain total runtime while reporting each executed exact-video
  pipeline stage independently with path-private monotonic timing.
- `0.3.16`: distinguish reusable cache records, required fingerprints, durable
  new records, and the complete no-read/no-write cache opt-out.
- `0.3.17`: add an explicit aggregate, path-private report mode for image and
  video duplicate scans, applies, and undo previews.
- `0.3.18`: timestamp normal human-readable console records by default, retain
  the explicit compatible spelling, and provide a plain-console opt-out without
  affecting structured JSON.
- `0.3.19`: reconcile the roadmap's retained release ledger and repository
  next-work guidance with the completed 0.3 stabilization.
- `0.4.0`: surface scan traversal failures, recommend validation before
  mutation, and prove corrupt or unsupported media remain visible findings
  without becoming automatic ignore policy.
- `0.4.1`: require complete namespace enumeration for mutation planning, undo
  simulation, duplicate analysis, and post-operation layout verification.
- `0.4.2`: require no-follow metadata inspection for every enumerated entry and
  reject names that disappear or change walk category before a plan is trusted.
- `0.4.3`: extract the shared cache safety and schema service, retain atomic
  legacy migration, and reject malformed generic evidence before reuse.
- `0.4.4`: expose strictly read-only cache health and evidence coverage without
  creating coordination state or following observed path components.
- `0.4.5`: warm strict exact-video evidence independently of duplicate planning,
  including an explicitly external writable-cache boundary.
- `0.4.6`: reuse exact-state whole-file hashes without making scan stateful,
  descriptor-pin checksum reads, and re-read cached content before mutation.
- `0.4.7`: establish the cache subsystem facade and document the package-wide
  ownership and dependency rules without changing behavior.
- `0.4.8`: reuse strictly validated, ffprobe-runtime-keyed normalized video
  structure and publish each hash/probe batch atomically.
- `0.4.9`: reuse strictly validated, Pillow-runtime-keyed displayed-pixel
  evidence and recheck cached content before image mutation.
- `0.4.10`: warm image, video, or all supported evidence without duplicate
  planning and preflight a combined request before its first cache write.
- `0.4.11`: persist strictly validated fresh health evidence without using old
  health to satisfy a current validation request.
- `0.4.12`: reuse exact compatible health only under an explicit flag, with
  every miss falling back to current descriptor-pinned validation.
- `0.4.13`: force recomputation of one named evidence family without deleting
  unrelated disposable records or changing media and action history.
- `0.5.0`: establish fresh, path-independent directional byte coverage with
  explicit complete, incomplete, and unproven evidence states.
- `0.5.1`: layer exact displayed-image coverage over byte-missing source
  identities without weakening or relabeling the byte-preservation contract.
- `0.5.2`: layer strict decoded-playback coverage over byte-missing source
  identities without weakening or relabeling the byte-preservation contract.
- `0.5.3`: combine fresh exact-byte, displayed-image, and decoded-video
  evidence only after both declared namespaces remain stable through a final
  pass, without claiming whole-device recovery or authorizing deletion.
- `0.5.4`: record the multi-assistant coordination decision in one ADR, keep
  its conventions in the authoritative instruction file, and reconcile the
  overlapping planning records without changing runtime behavior.
- `0.5.5`: stop validating a positively identified non-media file as media
  because of its extension, report the naming mismatch as a warning instead,
  and keep an empty media file an error.
- `0.5.6`: report confidence-gated container/extension mismatches while keeping
  historical validation evidence readable, stale, and refreshable.
- `0.5.7`: pluralize the architecture-decision directory and update every
  tracked link and current path reference without changing runtime behavior.
- `0.5.8`: adopt Apache-2.0 and complete a tightly controlled public transition
  with contained event-scoped CI, structured issues, private security guidance,
  and API-verified hosted controls.
- `0.5.9`: correct only confidently evidenced false media extensions through
  exact mapped-or-protected packaged policy and full image-frame decoding, with
  preview-first atomic journaled renames, stable target verification, and
  dependency-aware undo.
- `0.5.10`: simulate all preservation layers without destination `dups` while
  retaining complete physical evidence and requiring ordinary post-move proof.
- `0.5.11`: guide one declared baseline/working pair through the production
  runbook one child at a time, with private restart state, separate previews and
  applies, exact statuses, external-quarantine confirmation, and fresh final
  proof.
- `0.5.12`: make migration-root identity stable across the complete ancestry
  decision and contain every guided-coordinator command-line path resolution
  before evidence work or opt-in private-state creation.

## Independent review evidence

### Same-filesystem managed-quarantine design review

An independent Terra-medium design review was performed before implementation
against exact base `fa1444a1`. It found that the existing file-action journal,
coordinator binding, simulation aggregates, interruption model, and report
schema could not safely be stretched into an external directory move without
new explicit contracts.

| ID | Severity | Finding | Resolution |
| --- | --- | --- | --- |
| QUAR-001 | Blocker | Existing actions are collection-relative file or empty-directory operations and cannot truthfully journal one external atomic tree rename. | Resolved by a dedicated managed-tree action interpreted only through an explicit external target, while leaving ordinary schema-1 action parsing and execution fail-closed. |
| QUAR-002 | Blocker | Restart and unattended policy did not bind an external destination or exact reviewed tree plan. | Resolved by restart schema 5, unattended schema 3, saved destination context, and an exact path-private plan digest required before managed apply. |
| QUAR-003 | High | Simulation totals alone cannot authorize movement of a changing or unsafe review tree. | Resolved by complete descriptor-pinned no-follow manifest hashing, endpoint identity checks, pre-rename revalidation, and full post-rename rehashing. |
| QUAR-004 | High | An interrupted directory rename needs explicit two-endpoint reconciliation and exact restoration behavior. | Resolved by recognizing only one intact source or target, refusing every ambiguous state, and providing exact-target recovery plus atomic no-replace undo. |
| QUAR-005 | High | Ordinary final baseline-to-working verification does not prove the externally retained review tree. | Resolved by mandatory immediate retained-tree verification before committing the managed move, followed by the unchanged fresh final validation and ordinary migration verification. |
| QUAR-006 | Medium | Existing report wording could conflate bytes removed from the working namespace with physical space reclaimed on the same filesystem. | Resolved by report schema 3 and synopsis wording that keeps those quantities separate and exposes no destination or manifest digest. |

A subsequent read-only Terra-medium working-tree audit reported two additional
P1 concerns before the release candidate was committed. Independent exact-SHA
review then reported one release-truth finding and found no additional safety,
privacy, recovery, undo, policy, report, or test defect.

| ID | Severity | Finding | Resolution |
| --- | --- | --- | --- |
| QUAR-R01 | P1 | Normal undo accepted the current destination-parent identity instead of requiring the parent inode recorded by the forward move. | Rejected as an unsafe overconstraint after tracing the evidence boundary. Undo is a new explicitly previewed plan: it still requires the exact destination-path digest and the exact retained tree manifest plus inode, then binds the current parent inode through apply. This safely permits a legitimate remount or parent replacement without accepting different content or a plan-to-apply substitution. ADR 0106 now states that distinction explicitly. |
| QUAR-R02 | P1 | Schema-1 parsing accepted shallow malformed managed-tree actions and did not enforce the operation/tool association. | Resolved by exact `dups` source, identity-key/type/digest, destination-token, and bidirectional tool/operation validation during strict lifecycle parsing, with adversarial malformed-journal tests. |
| QUAR-R03 | P1 | Exact owner candidate `1f0f287` dated the v0.6.9 changelog and marked the roadmap release as shipped before protected publication evidence existed. | Resolved by restoring `Unreleased`, `Release candidate`, and planned-final-release wording. Per ADR 0090 and the tagged v0.6.8 precedent, only the separate post-tag release-truth change may promote those claims after the protected merge, exact-main gate, annotated tag, and tag workflow are observed. |

Renewed independent Terra-medium review accepted exact final owner head
`2388d5811cb8ae1708bfd4023fd6227fa7012b33` without findings. It rechecked the
complete managed-tree journal grammar, descriptor-pinned planning and apply
boundary, atomic no-replace move, interruption reconciliation, exact undo,
coordinator recovery, unattended-policy binding, report semantics, and
candidate release truth from a separate detached worktree. PR #65 run
`34781201431`, exact-main run `34781522839`, and tag release run `34781773024`
then passed their applicable gates. ADR 0107 owns the separate post-tag status
reconciliation; no implementation review finding is reopened by that
documentation-only change.

- Independent review rejected v0.6.0 candidate `6e700f0` with GUIDE-R04 and
  GUIDE-R05 after reproducing a warning-only validation that the loop crossed
  and a schema-valid same-binding lifecycle substitution that skipped six
  stages. The owner correction at exact head `e4746a1` pauses after every
  successful validation and requires exactly one expected successful state
  transition. Renewed independent review reproduced both attacks, reran all 485
  tests at 88 percent subprocess-aware coverage, verified hosted run
  `34638137395`, and reported no findings.
- Renewed independent review rejected PR #44 exact head `18c6573` with
  MIG-R03, GUIDE-R03, and two release-truth contradictions. The earlier hosted
  run `34138191253` passed every platform and the aggregate gate at that head,
  but is superseded by those blocking findings. Owner correction and a new
  exact-SHA independent review are required before merge.
- Renewed independent review rejected PR #44 exact head `fe209f8` with
  MIG-R02 after a real self-referential root symbolic link escaped the intended
  setup-status-2 boundary. Hosted run `34082891359` passed the classifier,
  Ubuntu, pinned Fedora 42, macOS, and the unconditional quality gate at that
  head, but passing automation does not override the blocking review finding.
- Codex independently reviewed PR #44 at exact head `27227e1` in a separate
  detached worktree, reproduced the base false-complete result and target
  setup-status-2 rejection on a real case-insensitive filesystem, reran all
  441 synthetic and real-FFmpeg tests at 88 percent subprocess-aware coverage,
  and reported no findings in
  [the exact-SHA review comment](https://github.com/nachiketbhujbal/python-media-organizer/pull/44#issuecomment-5562546868).
  Hosted run `34063366227` then passed the trusted classifier, Ubuntu, pinned
  Fedora 42, macOS, and unconditional aggregate quality gate at that same
  implementation head.
- Opus independently reviewed PR #42 at exact head `98183af`, reran all 417
  tests, and reported SIM-R01 plus SIM-R02 in
  [the consolidated review comment](https://github.com/nachiketbhujbal/python-media-organizer/pull/42#issuecomment-5465866835).
  The owner resolved both at `9b0d39e`; Opus then reproduced all 418 tests,
  verified hosted run `33284905006`, exercised both case-insensitive and real
  case-sensitive APFS behavior, repeated the exit-status contract, and
  [closed both findings](https://github.com/nachiketbhujbal/python-media-organizer/pull/42#issuecomment-5465979684)
  without requesting another owner change.
- Opus independently reviewed PR #41 at exact head `ab6fd6a`, reran all 394
  tests, reproduced six policy/evidence findings through the installed CLI, and
  reported them in [the consolidated PR review comment](https://github.com/nachiketbhujbal/python-media-organizer/pull/41#issuecomment-5465272172).
  EXT-R01 through EXT-R06 were resolved without changing the reviewer-verified
  descriptor, journal, collision, undo, privacy, or fail-before-state
  machinery. At exact head `7f34524`, Opus independently reran all 409 tests,
  verified hosted run `33280352968`, repeated every original reproduction, and
  [closed all six findings](https://github.com/nachiketbhujbal/python-media-organizer/pull/41#issuecomment-5465477638)
  without requesting another owner change.
- The maintainer explicitly transferred the Claude-authored v0.5.8 branch to
  Codex and directed a review before adoption. At that transfer boundary Codex
  traced the draft's workflow triggers and identified CI-009 plus CI-010; the
  rebased commit `35acf85` preserves the draft's authorship and subject, and the
  later owner commit resolves both findings. This requested transfer-boundary
  review closes the former straggler without leaving separate review debt.
- After rebasing onto released 0.5.7, the candidate passes all 372 tests at 88
  percent subprocess-aware coverage plus Ruff, Black, mypy, pre-commit, build,
  exact Apache-license comparison, and wheel/source license-metadata
  inspection.
- Baseline: 103 tests passed under the locked Python 3.11 environment.
- Ruff found import, modernization, closure-binding, and unused-import issues;
  its optional complexity pass identified the orchestration hotspots in
  REV-010.
- Independent typing found unsafe object narrowing in action-log deserialization
  and an imprecise selector file-object type.
- A first parent-only coverage run reported a misleading 42 percent. After
  subprocess instrumentation and direct adversarial tests, the current 167
  tests pass and the same suite reports 86 percent across real CLI child
  processes.

No private collection, path, filename, statistic, or media content was used or
recorded during this review.

## Migration-readiness clarification review

Independent Terra-medium review accepted documentation candidate
`173ac55ba42a928955858afcac66e20e7fa2c9d5` against `7080adf` without actionable
findings. The eight-file change records ADR 0109, separates planned engineering
completion from production sign-off, preserves byte versus media-content
claims, leaves copying and cleanup explicit, and retains required engineering
gates without demanding repetitive operational pilots. The reviewer inspected
a separate clean detached checkout and did not author the change or run the
owner's gates. Hosted checks and publication remain separate evidence.

## Version 0.7.0 retained-copy candidate

Independent Terra-medium design review of `cf06e24` identified four requirements:
separate retained scratch from the publishable stage; durably bind staging
identity through publication; protect copy dependencies and freshly revalidate
later workflow execution; and advance state, outcome, policy and report
contracts while disclosing filesystem-metadata limitations. The owner has
implemented those requirements in the candidate. The implementation review
sequence and its acceptance are recorded below; final release gates remain
separate.

Owner verification uses synthetic collections, injected partial writes and
publication interruptions, directory-replacement attacks, strict malformed
journal cases, and unchanged same-filesystem regression coverage. A disposable
APFS filesystem separately proved actual distinct-device copying and guided
coordinator reporting. No private collection or retained user evidence was
used. These checks establish candidate behavior, not release or production
readiness.

### Candidate review at 122d6c2

Independent Terra-medium review rejected this exact candidate with two findings:

- **COPY-R01 (P1): resolved; independently closed at `57e0fdf`.** A committed
  copy followed by interruption before coordinator state publication retried as
  a fresh apply and stalled on its occupied destination. Every copy apply now
  uses the strict recovery-or-fresh boundary with the original reviewed digest.
  Synthetic regressions interrupt that exact boundary, prove successful
  reconciliation without recopying, and reject an equal-content impostor.
- **COPY-R02 (P2): resolved; independently closed at `57e0fdf`.** A UUID-shaped
  unrecorded scratch file was accepted as an interrupted artifact. Each exclusive
  scratch leaf now records its token and device/inode in the strict append-only
  lifecycle before any media bytes are written. Recovery rejects unknown or
  replaced leaves, reconciles a recorded allocation interrupted before its
  completion record, and refuses an orphan created before that binding.

The initial candidate passed 687 tests with two distinct-filesystem fixtures
skipped in the ordinary macOS run; those fixtures were independently exercised
on a disposable APFS volume. That earlier passing gate did not detect these
review findings and is not acceptance of the corrected candidate.

### Renewed candidate review at 88f2b09

Independent Terra-medium review traced COPY-R01 and the injected/replaced-leaf
portion of COPY-R02 as corrected, but reproduced **COPY-R03 (P2)** on synthetic
data: removing a recorded partial from scratch still allowed recovery to
commit. **Resolved; independently closed at `57e0fdf`:** each artifact now
binds its destination-relative path and expected bytes as well as its identity.
Recovery accounts for every artifact in scratch or at that exact copied path,
rejects missing artifacts, and rejects even equal-byte staged files without
recorded allocation. Dedicated regressions cover removed partials, interruption
after an atomic per-file publication, and unrecorded staged files. The owner
also repeated actual distinct-filesystem and installed-artifact acceptance for
88f2b09; its complete suite passed 693 tests with the same two ordinary-run
filesystem skips. Those results precede the COPY-R03 correction.

### Accepted implementation at 57e0fdf

Renewed independent Terra-medium review found no actionable findings at exact
`57e0fdff5e605c052401dfb875f98cc4f5b6226e` and closed COPY-R01 through COPY-R03.
The reviewer independently ran the retained-copy tests: 39 passed, with the
actual-filesystem fixture skipped in that ordinary run, and verified a clean
detached checkout. The owner separately built source and wheel artifacts,
inspected safe archive members and exact license bytes, installed the wheel in
an isolated environment, and proved zero-write preview, actual distinct-device
copying, source retention and idempotent recovery on a disposable APFS volume.
The owner also ran both actual-device engine/coordinator tests successfully.
These are implementation and artifact acceptance facts; merge, release tag,
installed production version, hosted gates and production readiness remain
separate evidence.

## Version 0.7.0 publication evidence

The independently accepted final candidate `fe28e12` passed PR #69 run
`42334776314`, merged as `2af3cb4`, and passed exact-main run `42335212722`.
After explicit maintainer approval, annotated tag `v0.7.0` was published at that
merge and tagged run `42335973647` passed. The installed command reports
`pymo 0.7.0`. ADR 0111 records artifact identities and the separate release-truth
reconciliation; no acceptance claim relies on a skipped platform gate.

Independent review of release-truth head `3c90715` found RELEASE-TRUTH-R01:
the authoritative `migrate --json` instruction still named report schema 3.
The owner corrected it to the implemented schema 4 while preserving read-only,
privacy and compatibility requirements. The other release claims and safety
boundaries were accepted; renewed exact-head documentation review is required.


## Version 0.7.1 policy-authoring review

The separate Terra-medium design review required physical descriptor reads to
remain distinct from virtual names, shared deterministic mutation planners,
and refusal of future managed-quarantine identities rather than invented
inodes or weakened manifests. ADR 0112 records the retained-in-place scope.

Independent exact-SHA review rejected `089b683fbf7818e9c8683906866aa0c111d09f19`:

- **AUTH-R01 (P1): resolved; independently closed at `1bae676`.** The candidate's
  inner proposed schema-5 policy could be extracted and executed without the
  separate acceptance step. Authored execution now requires a strict acceptance
  declaration and a separate create-once receipt binding the reviewed candidate,
  exact accepted policy bytes, exact path and version. Tests use real acceptance
  and explicitly refuse extracted proposals before run-state creation.
- **AUTH-R02 (P1/P2): resolved; independently closed at `1bae676`.** A scratch leaf
  substituted just before atomic rename could appear at the requested output
  before the post-publication identity check failed. Presence alone now grants
  no authority: the exact policy is verified before a separate receipt can be
  published, and execution checks both artifacts independently. Adversarial
  tests substitute a different valid policy or receipt at each rename boundary,
  retain all failed artifacts, and prove no run or mutation can start.

The initial owner suite passed 737 tests with two ordinary-run distinct-device
skips; the independent focused suite passed 40. Those passes did not detect the
review findings. The initial Fedora CI run also exposed a test fixture's
unavailable optional H.264 encoder. The remux fixture now uses the portable
native MPEG-4 encoder, preserving the real decode/remux test without a new skip.


Renewed independent review at `83b2a9c946c016d48a1e4c3c759fa442a91cf5a1`
closed AUTH-R01's extraction bypass but kept AUTH-R02 open: replacing receipt
scratch with identical bytes left a loadable receipt after acceptance failed.
The earlier regression used different-policy bytes and missed this identity
case. The owner now binds the verified policy device/inode and the receipt's
own exclusive scratch device/inode inside the receipt payload; fresh loading
compares both with pinned current objects. Additional regressions cover exact-
byte receipt substitution and late identical-byte policy replacement. Renewed
exact-SHA review remains required. The preceding owner gate passed 748 tests
with two ordinary-run filesystem skips; that result predates this correction.


Independent Terra-medium review accepted exact implementation
`1bae6760fe66bdaf49d8dc3ccc6bc63e96964006` without further actionable findings
and closed AUTH-R01 and AUTH-R02. The reviewer independently repeated the
same-byte receipt scratch substitution and confirmed both acceptance failure
and subsequent loading refusal. Twelve focused extraction/substitution/receipt
tests passed, with 41 other focused-suite tests deselected, and the detached
checkout and complete diff were clean. Full owner, artifact and hosted gates
remain separate evidence; this acceptance does not authorize real-media cleanup.


The final owner implementation gate passed 750 tests with two existing
ordinary-run distinct-filesystem skips, at 88 percent subprocess-aware coverage.
Ruff, Black, mypy, all pre-commit hooks, source/wheel builds and isolated
installed-package plan/review/accept/execute acceptance passed. The synthetic
installed workflow preserved every source byte and retained duplicate files.
No production collection, planner, cleanup or PyPI publication was involved.


## Version 0.7.1 publication evidence

Final independently accepted candidate `213cc6b` passed PR #71 run
`42341103475` and merged as `b81e5cbe8971d948ed0f789dca3e6f42d72a5f88`. Exact-main run
`42341600102` passed every required platform and quality gate before the
approved immutable tag `v0.7.1` was published. Tagged run `42342058037`
passed, and the installed command reports `pymo 0.7.1`. ADR 0113 records the
separate post-tag reconciliation and exact tagged artifact identities. No
production collection, planner, cleanup or PyPI publication was involved.

## Version 0.7.2 queue planning candidate

The owner implements ADR 0114's declaration-only queue boundary. An independent
Terra-medium design review required whole-queue endpoint separation, private
artifact and receipt rechecks, complete ordered policies, buffered successful
output and an explicit distinction between declaration checks and media evidence.
The owner incorporated those requirements without delegating implementation.

The first 66 focused synthetic tests pass, including cross-job overlaps,
case/Unicode absent-target aliases, policy/receipt substitution, late root and
state changes, schema refusals, path privacy and zero-write snapshots. Static
checks, all pre-commit hooks, source/wheel builds and an isolated installed
two-job planning/refusal check pass. The complete coverage suite is running;
independent exact-SHA implementation review and hosted gates remain pending.
No production media or migration planner was accessed.

Independent Terra-medium review rejected `a629d88` with **QUEUE-R01 (P2)**:
the shared private artifact reader reopened a full parent pathname after an
ancestry check. A transient intermediate symbolic-link substitution could read
an unrelated private file before a later check detected the change. The reviewer
reproduced the outside read; the original 66 focused tests and 816-test owner
gate (two existing distinct-filesystem skips) did not detect it.

The owner correction retains component-relative no-follow descriptors for the
entire private ancestry through leaf access, verifies trusted permissions and
links, and binds queue reads to their initially observed ancestry. Private
artifact publication uses that same anchored parent. New regressions inject
ancestor swaps before directory opening and after parent pinning, assert that
the outside file is never opened, and reject regular-parent substitution before
the read. A controlled distinct-device topology test covers the retained-copy
planning projection without accessing external media. Renewed exact-SHA review
and the corrected complete gate remain pending.

Renewed review at `9972354` closed QUEUE-R01 and identified **QUEUE-R02 (P2)**:
nested acceptance parsing reopened the policy and receipt without the queue's
initial parent binding. Replacing that parent with another real private
directory could expose unrelated receipt bytes before later refusal. The owner
now carries the initial full ancestry through the initial policy read, shared
parser, receipt loading, subsequent receipt bookkeeping read and acceptance
rechecks. Five end-to-end queue substitutions assert that no unrelated file
inode is opened. Relative policy locators containing `..` retain compatibility
through lexical normalization before no-follow traversal. Renewed review and
the final complete gate are required for this correction; earlier results are
not its release proof.

Independent Terra-medium review accepted exact corrected implementation
`dee1f44c7acbf3cbd3b53e15da1d10ef7bcaa49d`, closed QUEUE-R01 and QUEUE-R02,
and found no further actionable issues. The reviewer independently ran all 133
queue-planning and policy-authoring tests and checked the complete diff. The
owner also passed those 133 tests, Ruff, Black, mypy, all-file hooks, source/wheel
builds and an isolated installed two-job planning/refusal check. Every packaged
source/config byte matched that exact candidate. The final complete coverage
suite and protected hosted gates remain separate publication prerequisites;
this record does not claim a release or production sign-off.


## Version 0.7.2 publication evidence

Final independently accepted candidate `2c807f8` passed PR #73 run
`42391958578` and merged as `481e16de0504c2cd09a365710d73ed8ec7100902`. The complete
owner gate passed 830 tests with two existing distinct-filesystem skips at
88 percent subprocess-aware coverage; all static, hook, build, archive and
installed-package checks passed. Exact-main run `42392567482` passed
every required platform and quality gate before immutable tag `v0.7.2` was
published. Tagged run `42393170285` passed. ADR 0115 records exact
artifact identities and the installed `pymo 0.7.2` command. The maintainer
requested a pause before further evaluation or engineering. No production
collection, workbook, cleanup or PyPI publication was involved.

## Version 0.7.3 sequential queue execution

Independent GPT-6.1 Terra Medium review rejected initial implementation
`54262276aad786c006056f46b730d9d7c70f9565` with two reproduced findings.
The owner and reviewer each passed 853 tests with two existing filesystem
skips and 88 percent subprocess coverage on that candidate. Passing tests did
not discharge the findings. The reviewer also passed 103 focused queue tests
and static checks; its isolated hook setup lacked DNS, while the owner hook
gate passed. The subsequent review rounds and final acceptance are recorded below.

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| QUEUE-EXEC-R01 | High | A replaced lock could admit another coordinator while the first queue noticed replacement only after the job finished. | 0.7.3 | Resolved: original takeover probe independently refused at 00a72dd; original lock is checked at engine transitions and bound private I/O. |
| QUEUE-EXEC-R02 | High | A replaced private state directory could receive stage logs, outcomes and state after exclusive queue allocation. | 0.7.3 | Resolved: original replacement probe independently refused at 00a72dd; stage state, logs and outcomes retain the directory binding through child setup. |

Synthetic regressions replace and acquire the lock, replace the state directory
before log allocation, at actual child launch and during state replacement,
and assert refusal without writes into the replacement or later-job starts.
Existing state/outcome/policy schemas and the single-collection default remain
unchanged; private child binding is a constraint, never media authority.

Renewed review of `00a72dda0b641be8c6cd90ed4fb7725b39906a0f` independently
closed the original probes and passed 127 focused queue/outcome tests, but
reported two further blocking defects. The owner full run exposed three stale
lifecycle attack injectors that lacked the newly optional `private_io` keyword;
the injectors now forward that argument while retaining their original attacks.
The run was not treated as a passing gate.

| ID | Severity | Finding | Resolution target | Status |
| --- | --- | --- | --- | --- |
| QUEUE-EXEC-R03 | Medium | A changed private output binding could escape the child outcome error boundary with a traceback. | 0.7.3 | Resolved and independently closed at c0409fd: binding failures use the existing path-private outcome error; real child lock/directory substitution tests passed. |
| QUEUE-EXEC-R04 | Medium | A replacement owner-private regular file could receive appended stage logs after the original log was allocated. | 0.7.3 | Resolved and independently closed at c0409fd: original log identity reaches child startup and post-child checks; replacement sentinels remain unchanged. |

Independent Terra-medium review accepts implementation
`c0409fd85e31a9672c9538930bf05620904f5dbc` without new findings and closes
QUEUE-EXEC-R01 through R04. The reviewer independently replayed all four
attacks, passed 131 queue/outcome tests and the three updated lifecycle attack
tests. The owner passed 140 focused tests and the static/all-file hook gates.
A rebuilt isolated installed wheel completed a two-job synthetic workflow,
preserved baseline bytes, kept preview zero-write and refused existing state;
wheel and source archive members, packaged source bytes and license were checked.
The complete owner gate passed 862 tests with two existing distinct-filesystem
skips at 88 percent subprocess-aware coverage. Protected hosted gates remain
separate release evidence.

## v0.7.3 publication evidence

Final documentation-only candidate `496ee4700dc4e66b2f36de8b252a529f0b0f2610`
was independently accepted with unchanged source after implementation acceptance
at `c0409fd85e31a9672c9538930bf05620904f5dbc`. PR #75, exact-main and tagged
release gates passed. ADR 0117 records exact tag, artifact and installed-wheel
proof. QUEUE-EXEC-R01 through R04 remain resolved; no review waiver was used.

### RELEASE-073-R01 — stale current queue guidance — resolved

Independent review of post-tag documentation head `3ab52b8` found an
unqualified current handoff paragraph still classifying multi-collection queues
as research. It now distinguishes released planning/execution, promoted
recovery/reporting/scheduling, and remaining rescue/naming/cleanup research.
Historical release and ADR narratives remain unchanged. This correction changes
no runtime behavior or immutable release artifact.

## v0.7.4 queue recovery candidate

Codex owns ADR 0118 and the implementation branch; independent GPT-6.1 Terra
Medium review owns no implementation files. Early design review required holding
all existing locks before lifecycle inspection and retaining them through
execution, plus exhaustive orphan-marker refusal and committed managed-tree
proof. These requirements are implemented with focused adversarial coverage.
Independent review accepts corrected implementation
`bf96be78b11c6e1057b3cb8d303ee04aaec8d039` with no remaining findings.
The reviewer independently passed all 38 recovery tests. The owner passed 900
tests with two existing distinct-filesystem skips at 88 percent subprocess-aware
coverage, plus Ruff, Black, mypy and all-file hooks. Candidate source/wheel
inspection and isolated installed interrupted two-job recovery passed, preserving
baseline snapshots, completed jobs and zero-write previews. Hosted and tagged
release evidence remains separate.

### RECOVERY-R01 — retained evidence became stale after preflight — resolved

Independent review of `5403b75` found that recovery checked managed retained
trees and unresolved journals only during initial inspection. Directory and
private-state identities could remain unchanged while retained bytes or the
journal changed before a later job ran. The owner now revalidates retained tree
and journal evidence at every recovery execution boundary and before success,
including completed jobs. Between-job tree/journal mutation and final-boundary
regressions cover the correction. Renewed review at `bf96be7` accepts the fix.

### RECOVERY-R02 — unsigned terminal manual state reused old proof — resolved

The owner identified an unsigned terminal manual-policy risk and requested an
independent reproduction. Review at `5403b75` confirmed that adding unrepresented
source content after final verification still allowed resumed unattended sign-off
from historical outcome data. Recovery now refuses unsigned terminal manual
state until fresh verification and human review; authored recovery retains fresh
namespace rederivation. Regressions cover unchanged/manual and changed-source
manual/authored cases. Completed historical records create no new sign-off.

## v0.7.4 publication evidence

Independent review accepted final documentation-only candidate
`5e69048b7abeadcd1d323a6973a92b04b1b390fe` with unchanged source after acceptance
of implementation `bf96be78b11c6e1057b3cb8d303ee04aaec8d039`. RECOVERY-R01
and R02 remain resolved; no review waiver was used. PR #77, exact-main and
immutable tagged release gates passed. ADR 0119 records exact run, tag,
artifact and installed recovery proof. Release records do not change runtime
behavior or turn historical completion into fresh preservation evidence.

## v0.7.5 historical queue reports

ADR 0120 separates historical reporting from recovery. Owner tests exercise
mixed states, interrupted and retried work, missing or changed artifacts,
privacy, and retained evidence without fresh media reads.

**QUEUE-REPORT-R01 (high, resolved in v0.7.5).** Independent review
of `0fefd1060510effc2510806d8888b4261d710ee9` confirmed that changing a
successful managed quarantine's recorded byte count or manifest digest could
still return signed-off status. The report now checks both successful managed
results against the authorized plan and compares stable applied decisions
with the approved preview. It uses the same parsed outcomes for those checks
and reporting. Regressions also cover a changed rename decision digest and
final verification byte count. Any contradiction suppresses the entire report.

Independent Terra Medium review accepted the corrected commit
`9675665f34d93bc23b4ffbc7bbb7327c37ce44e1` after passing all 33 reporting tests.
No review waiver was used. ADR 0121 records the owner checks, protected
merge, immutable tag and installed artifact verification.

**QUEUE-HELP-01 (low, open).** Installed `pymo queue report --help` omits
`queue` in its usage line. The report guide gives the full working invocation.
Correct the nested parser label and test its help in a future change.

## v0.7.6 collection analysis

**ANALYSIS-R01 (high, resolved).** Independent Terra review of
`b313e618220a2ffdb5148d2626d87db54e10a352` reproduced a case-insensitive
alias of the review directory being counted as potential savings. Match the
discovered directory by physical identity before inspection and recheck that
binding at completion. Regression tests cover both volume naming conventions
and a directory replaced during analysis.

Independent Terra Medium review accepted the corrected implementation
`2c0d844c3b9f52d97a8941c91979c3e452c61a9c`. All 11 focused tests passed.
ADR 0123 records the protected merge, tag and installation checks.

## v0.7.7 still-image coverage

**IMAGE-R01 (medium, resolved).** Independent Terra review of
`869acd8659f25b6b1c77d6be7751f040a5f2a451` found an unsupported-format
warning could mask a failed JPEG when the input contained a HEIF type box.
Require a HEIC or HEIF name as well as a recognized box and an unavailable
decoder. Both standard and full regression cases failed before the fix.

**DIST-R01 (medium, resolved).** Owner inspection of the local candidate
source archive found an untracked tool settings file. Git's local exclude
rules alone do not constrain the build backend. Select public project
paths explicitly and compare archive membership to tracked files before
accepting a build. The affected trial archive was never published.

**IMAGE-T01 (test isolation, resolved).** A direct validation call inherited
the preceding command's human console handler. A two-test sequence reproduced
the capture failure. Exercise both calls through the CLI dispatcher so each
selects structured output and binds its own capture stream.

Independent Terra Medium review accepted the corrected implementation
`ad4d5952efc3a2071d003ac3e17213e56ed71d10` after rechecking the final
test-only and review-ledger changes. The previous review passed 21 focused
tests. No waiver was used. ADR 0127 records the owner checks and tagged
distribution verification, including archive membership.

## v0.7.8 GIF playback

Independent Terra Medium review accepted
`365bbbfa3910b1f14788cbb5faacb831ff918cff` with no findings or waivers.
All 34 reviewer checks passed, including FFmpeg generation. The review
covered structural and LZW checks, frame composition, timing, loops,
disposal, correction, cache compatibility and disclosure boundaries.
ADR 0128 narrows the historical animation exclusion in MIG-010 only for
supported GIF playback. ADR 0129 records the owner and release checks.

## v0.7.9 hosted CI reliability

Independent Terra Medium review accepted
`983d05db54aa61f41ebe4f9dca1bbdf1a8a5ef48` with no findings or waivers.
All 21 focused reviewer checks passed. Review covered the platform setup,
immutable references, fixture isolation and mandatory cross-filesystem
test evidence. ADR 0131 records the local and hosted results, including
the runner allocation retry.

## v0.7.10 canonical extensions

Independent Terra Medium review accepted
`809e17528d519b7bf5d8bfb44916920cb999732a` with no findings or waivers.
All 117 focused reviewer checks passed. The review covered protected
signature and decoder agreement, preservation settings, case-only changes,
collision planning, journal recovery, undo and virtual paths.
ADR 0133 supersedes the valid-alias default while retaining the conservative
mapping boundaries of EXT-001 and EXT-R02. ADR 0134 records verification.

## v0.8.0 synthetic video benchmarks

Independent Terra Medium review accepted
`a0e906a70d99e3b942b627026e5016b0b2f4fa95` with no findings or waivers.
All 32 focused reviewer checks passed. Review covered temporary synthetic
inputs, per-frame and timing equality, audio and playback digests, cache
checks, planning, cancellation, cleanup, reporting limits and packaging.
The owner ran the longer suites and verified the distributions. See
[ADR 0136](adrs/0136-v0.8.0-release-truth.md).

## v0.8.1 single-worker video SHA-256

Independent Terra Medium review accepted
`a0154b7bb340c77e7f5f03cbdcf0ef966802613b` with no findings or waivers.
All 97 focused reviewer checks passed. The owner passed 202 focused
checks and verified synthetic parity, damaged input handling, long streams,
cache upgrade and reuse. See [ADR 0137](adrs/0137-streaming-video-sha256.md)
for the cache acceptance decision and [ADR 0138](adrs/0138-v0.8.1-release-truth.md)
for the release evidence.
