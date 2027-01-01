# python-media-organizer project instructions

This is the durable, local-first Python project for safe media collection
organization. The package is `python-media-organizer`, its import package is
`pymo`, and its CLI command is `pymo`. Release versions come from Git tags;
never duplicate the version in source or static project metadata.

## Start here

- Read `HANDOFF.md` completely before making changes.
- Read the relevant modules and tests before editing behavior.
- Keep all repository language generic: say `collection`. Never record private
  sample collection names, paths, media, statistics, or identifying metadata.

## Non-negotiable safety and privacy rules

- Default every mutating command to dry run; require `--apply` to change files.
- Never delete media automatically and never overwrite an existing file.
- Resolve collisions safely for forward operations. Require exact restoration
  paths for undo and abort on conflicts.
- Perform file moves with descriptor-relative, atomic no-replace operations.
  Never replace them with check-then-rename or a non-atomic cross-filesystem
  copy fallback.
- Preserve the collection-local, append-only
  `{collection-name}-actions-log.jsonl` audit trail.
  Undo appends events and never rewrites or removes history.
- Preflight complete undo plans before mutating and verify every applied run.
- Parse action-log schema 1 as a strict lifecycle and fail closed on unknown,
  duplicate, out-of-order, malformed, or inconsistent records.
- Reject unsafe symbolic links and do not follow media outside the collection.
- Keep processing local. No telemetry, analytics, automatic networking, cloud
  AI, hosted model fallback, or automatic downloads.
- Persistent logs are opt-in because paths and filenames are sensitive.
- Keep `--visibility full`, `private`, and `quiet` as explicit profiles over
  existing console and disclosure controls. The default remains path-private;
  no profile creates persistent output or changes its independent threshold.
  Reject ambiguous profile/legacy-selector combinations before logging or
  collection work, and never let full visibility weaken aggregate summary,
  cache-status, or migration-report privacy contracts.
- Prefix every physical line of normal human-readable console logging with an
  ISO timestamp by default. Keep `--no-timestamps` as the explicit console
  opt-out, retain `--timestamps` for compatibility, and never prefix structured
  JSON, help, version, or argument-parser output.
- Keep ignored path names private by default. `--verbose` may add diagnostics
  but must not reveal ignored paths; only the explicit `--show-ignored` option
  may list them, using deterministic collection-relative paths.
- Keep duplicate-finder `--summary` output aggregate and path-private across
  forward scans, applies, and undo previews. It must suppress collection paths,
  filenames, run IDs, group/action details, and per-file skip reasons. Reject
  its use with `--show-ignored`; do not weaken analysis or verification.
- Keep packaged ignore defaults active for every forward command. Ignored paths
  are never moved, renamed, fingerprinted, deleted, or action-logged.
- A collection `.pymo.toml` or explicit `--config` may only extend packaged
  list defaults. Allow the validated video timeout override and the boolean
  extension preservation preference. Keep correction mappings packaged-only.
  Reject malformed or unsafe configuration before mutation. Undo is driven by
  recorded actions and remains independent of current configuration.
- Treat `.pymo.sqlite3` as derived, disposable cache data, never as the
  authoritative action history.
- `cache status` is strictly read-only: it must not create a cache, lock,
  sidecar, directory, action record, or media state. Its normal output remains
  path-private, and an explicit cache path selects inspection only.
- `cache warm {images,videos,all}` may write only disposable cache state. It
  must never group duplicates, create `dups`, alter media, or append action
  history. A combined warm validates all selected layouts and required native
  tools before its first cache write. An explicit cache path keeps the
  analyzed collection free of cache and lock writes.
- `cache refresh {images,videos,validation-standard,validation-full}` must
  recompute only the selected evidence while preserving unrelated cache rows.
  It may replace disposable records atomically but must never delete cache
  siblings, mutate media, create duplicate trees, or append action history.
  Validation refresh always performs a fresh check; it never consumes old
  health evidence.
- Treat recognized historical validation algorithms as structurally valid but
  stale and non-reusable. Cache status remains readable and targeted refresh
  publishes current evidence while preserving historical and unrelated rows;
  unknown or malformed algorithms still fail closed.
- Bind exact-media analysis to a stable regular-file state. Revalidate complete
  duplicate groups before apply and retained originals through journal commit.
- Keep exact-media classification, hashing, probing, and decoding pinned to
  stable, collection-anchored no-follow descriptors. A before/after pathname
  check alone does not prevent a transient read outside the collection.
- Treat an invalid derived cache as an explicit early error. Never delete or
  replace it automatically; `--no-cache` is the deliberate bypass.
- Open an existing SQLite cache through a stable collection-anchored no-follow
  descriptor. A pathname check followed by `sqlite3.connect(path)` is not a
  safe cache-read boundary.
- Serialize cache readers and writers with the dedicated collection lock.
  Build writes as fully validated private staging databases, sync them, and
  publish with an atomic no-replace or verified exchange; never write through
  the public cache pathname.
- `scan` must never alter media, collection layout, or action history. Exact
  video dry runs may update the documented disposable fingerprint cache by
  default; `--no-cache` restores a zero-cache-read/write run.
- A checksum scan may reuse exact-state whole-file observations but must use the
  zero-write cache snapshot path: it never creates a cache, lock, sidecar, or
  observation. An explicit scan cache path is read-only.
- Reuse a whole-file hash only for an exact collection scope, relative path,
  device, inode, size, modification-time, and change-time match. Recompute any
  reused hash contributing to an applied exact-video result before creating
  duplicate directories, action history, or moves.
- Reuse normalized ffprobe structure only for the matching content SHA-256,
  persisted probe algorithm, and exact ffprobe runtime. Validate every selected
  payload before use; malformed compatible evidence fails closed. Publish hash
  observations and newly computed probes from one inspection batch in one
  atomic cache update.
- Reuse displayed-pixel fingerprints only for matching content SHA-256,
  persisted normalization algorithm, and exact Pillow runtime. A cached hash
  contributing to an applied image result must be freshly descriptor-pinned and
  recomputed before creating duplicate directories, action history, or moves.
- Describe video-cache activity as reusable records, fingerprints required,
  and new records actually persisted. When `--no-cache` is selected, state the
  no-read/no-write boundary without implying that a lookup or update occurred.
- Scan inventory, classification, and checksum facts must come from stable file
  state. Omit detected changes and report only their aggregate count by default.
- `validate` is media-non-mutating: it never repairs, quarantines, moves,
  deletes, or action-logs media. Fresh standard/full checks may publish
  disposable validation evidence by default; `--no-cache` is a complete
  cache-read/write opt-out and `--cache` keeps derived state outside a read-only
  collection. Collection roots and filenames are private by default;
  filenames require explicit `--show-files`. An unreadable subtree is a health
  error, and changing input supersedes any decoder conclusion.
- A meaningful non-media content signature outranks a media extension. Never
  promote a file to a media kind on its extension once content has been
  positively identified as non-media; report it as a warning-severity naming
  mismatch, invoke no decoder or native media tool for it, and count it as a
  non-media file. An empty stream is the absence of a signature rather than a
  non-media one, so an empty media file is still validated and still an error.
- Report a video container/extension mismatch only from a successful existing
  extensionless ffprobe result with an integer content-probe score from 50
  through 100, a non-empty demuxer family, and an explicitly mapped packaged
  extension. Compare normalized families, keep
  the finding warning-only, and make no accusation for weak, malformed,
  missing, or unmapped evidence.
- `correct-extensions` must use fresh collection-anchored descriptor evidence,
  never cached validation, fully decode every image frame, and use only
  packaged canonical/synonym policy with exact mapped-or-protected coverage.
  Default to canonical lowercase spellings. The preservation option keeps
  valid alternatives and capitalization. Only a matching JPEG or GIF signature
  and fresh complete decode may override HEIC or HEIF name protection.
  Require the exact directory spelling for case-only changes and undo.
  Keep meaningful non-media signatures, TIFF-derived image
  containers, shared or audio-capable video families, raw elementary streams,
  weak probes, unsupported formats, corrupt inputs, and custom extensions
  untouched. Protect `dups`, preview by default, hash every planned source from
  the evidenced descriptor, use the atomic action-log rename boundary, and
  rehash applied targets during final verification.
- Never use cached validation health to satisfy an ordinary standard or full
  validation request. Persist results only after a current descriptor-pinned
  read. Key them by exact content, profile, semantic classification context,
  and applicable local runtimes, with an exact file observation.
- Validation evidence may satisfy work only under the explicit
  `--reuse-validation` mode. Require an exact observation, hash, profile,
  semantic context, algorithm, and runtime match; reopen every proposed hit
  through the stable descriptor boundary before accepting it. A miss or change
  falls back to fresh validation. Do not recommend reuse for migration sign-off.
- Keep validation content reads pinned to the same stable descriptor boundary.
  Do not reintroduce pathname-based decoder opens after a separate state check.
- `verify-migration` is directional and report-only. It must never write cache,
  lock, configuration, media, duplicate trees, or action history to either
  root. Hash current content through stable collection-anchored descriptors;
  do not let names, paths, aggregate sizes, or cached historical health prove
  byte preservation.
- `verify-migration --simulate-without-dups` must hash the complete physical
  destination and inventory its `dups` tree separately before excluding those
  regular files from every destination evidence layer. Keep unsafe or
  incomplete review-tree evidence fail-closed, revalidate the complete physical
  namespace, label every verdict simulated, and never present simulated
  completion as observed post-quarantine sign-off or deletion authority.
- A migration success claim is relative to its named evidence contract. Keep
  unique-byte coverage distinct from duplicate multiplicity and destination
  extras. Incomplete source evidence is `unproven`; missing identities are
  definite only when destination evidence is also complete. Paths remain
  hidden unless `--show-files` or `--show-ignored` is explicit.
- Keep exact displayed-image evidence layered over, not substituted for, byte
  evidence. Pixel equivalence never proves metadata, encoding, container, or
  source-file bytes. Decode migration candidates freshly through the shared
  versioned algorithm; unsupported, unsafe, changing, or unreadable inputs do
  not receive an exact-image claim.
- Keep strict decoded-video evidence equally separate from byte preservation.
  A playback match does not prove source containers, metadata, codec bitstreams,
  or file bytes. Use the shared versioned probe/fingerprint primitives, resolve
  native tools only when required, and preserve every conservative unsupported
  stream, decode, timeout, and concurrent-change boundary.
- A final migration success requires fresh layered accounting plus a final
  re-discovery of both declared namespaces. Do not use cache evidence, hide an
  unsupported source format, or issue `complete` while any in-scope content or
  filesystem evidence is unreadable, unstable, unsupported, or unaccounted.
  Completion is eligible for human sign-off only and never proves whole-device
  recovery or authorizes automatic deletion.
- `migrate` must retain its one-stage-at-a-time engine. The foreground `--run`
  loop may chain only routine successful read and preview stages, must reload
  strict state as exactly one expected successful attempt without changing its
  root/version/options/creation binding, revalidate both collection identities
  between children, pause after every successful validation so warning-only
  findings remain reviewable, and stop at every apply, duplicate-disposition,
  failure, unsafe-state, and final-signoff boundary. Without an explicit private
  log directory it is
  zero-write. Restart state is bookkeeping rather than evidence or action
  history; bind it to the exact roots, pymo version, options, and ordered
  attempt lifecycle. Preserve every preview and explicit apply boundary, return
  real child statuses, permit only reviewed validation status 1 to be
  acknowledged. At duplicate disposition, accept only explicit
  retained-in-place, managed same-filesystem quarantine, or human-managed
  absent-`dups` confirmation before fresh final evidence. Retention must require
  a real non-symbolic `dups` directory when reviewed files exist. Managed
  quarantine must preserve its separate preview and apply boundaries and
  advance only after the dedicated child verifies its journaled move. Never
  rescue-copy, cross-filesystem move, delete, batch past a checkpoint, or write
  persistent logs by default.
- `migrate --resume` may locate only one explicitly named existing private
  state directory. Recover roots and options from strict state, accept only
  exactly matching option repetitions, revalidate all ordinary state, outcome,
  root, version, separation, and checkpoint boundaries, and never auto-discover
  state or treat restart bookkeeping as evidence or authority.
- `migrate --unattended` must bind the first accepted private policy payload
  SHA-256 into both a separate create-once no-replace private record and
  restart state, and require all three surfaces to agree on every unattended
  resume. Require the unattended log directory to remain owner-private with
  ancestry owned only by root or the current user, permitting a group- or
  world-writable ancestor only when it is sticky. Bind reviewed mutation
  decisions to descriptor-pinned
  planned source bytes, recompute before apply, and carry organization and
  rename evidence through the journaled move boundary. Never let a replacement
  at the same path or a substituted valid policy inherit prior authority.
- `policy plan` composes target-local namespace transitions over unchanged,
  descriptor-pinned bytes and never writes collection state or scratch media.
  Only explicit external private artifacts may be written, with `--apply` and
  no replacement. Candidates are not authority. `policy accept` requires the
  exact reviewed digest, full fresh rederivation, unchanged roots/configuration,
  and separate `--apply` before publishing an owner-private policy and a
  separate create-once acceptance receipt. Schema 5 requires that receipt to
  bind exact candidate and policy bytes, path, version, the verified policy
  inode and its own exclusively allocated inode; extracted drafts or
  incomplete/substituted publications grant no authority. Author only
  complete retained-in-place, no-cache plans; refuse underivable managed
  quarantine identities and incomplete or unsafe evidence. Schema-5 authored
  execution must revalidate initial baseline and planned working namespaces
  at every stage, alongside the existing fresh child/checkpoint checks. Keep
  schema-4 manually authored policies compatible; never relax quarantine
  bindings to make virtual planning succeed.
- `queue plan` reads only explicit private control artifacts and filesystem
  metadata. It must never run a child or create media, cache, locks, logs,
  action history, state or authority. Bind complete exact policies and root
  identities, reject cross-job overlap and occupied new-job destinations, and
  recheck every declaration before emitting a whole path-private plan. Keep
  media evidence, capacity and future destination availability explicitly
  unchecked; execution and recovery are separate roadmap units.
- `queue run` defaults to the zero-write declaration preview. Only explicit
  `--apply` executes complete bound policies sequentially through the existing
  unattended engine. Recheck original manifest/policy/receipt/root bindings,
  exclusively publish each new private state directory, never adopt occupied
  state, and verify terminal lifecycle/outcomes before advancing. Stop on the
  first unhandled status or interruption and retain partial state. Queue
  bookkeeping grants no checkpoint authority, retry, cleanup or concurrency.
- `queue resume` is an explicit existing-state recovery surface, preview-only
  without `--apply`. Hold every existing job lock across whole-queue preflight
  and execution, retain descriptor-relative private I/O, and refuse incomplete
  initialization, unreferenced artifacts, failed mutations or unresolved action
  journals. Validate completed jobs without rerunning them; require explicit
  ordinal selection for failed read/preview retries. Individual selection must
  not imply whole-queue completion or waive another job's unsafe state. Never
  infer lost child completion or treat recovery as fresh preservation sign-off.
- `queue report MANIFEST [--json]` projects all declared jobs from a locked,
  read-only snapshot. Preserve per-job uncertainty, strict policy and outcome
  checks, private ordinals, and the distinction between completed stages and
  recorded sign-off. Refuse partial output on unsafe or changing records.
  Never open media content, create state or treat history as fresh evidence.
  Version the public schema before changing fields, types or semantics.
- `migrate --json` is an explicit read-only projection of one existing strict
  coordinator run. Require its existing private state and lock, validate the
  complete lifecycle and typed outcome history, recheck state, outcomes, and
  collection identities before emitting deterministic path-private schema 4,
  and never combine it with a workflow action or create state. Keep the human
  synopsis on the same projection. Change the schema version before changing
  any public field, type, allowed value, or meaning.
- Default `quarantine-dups` may move only the complete working `dups` directory to one
  explicit same-filesystem retained destination. Preview by default, require
  `--apply`, bind the exact destination and descriptor-pinned tree manifest,
  use one atomic descriptor-relative no-replace directory rename, append the
  collection action history, and fully rehash after movement. Exact undo and
  interruption recovery require the same explicit destination. Never copy,
  delete, follow links, accept unsafe or changing tree entries, or claim that
  a same-filesystem move reclaimed physical storage.
- Explicit `quarantine-dups --copy --copy-reserve-bytes N` is a separate
  cross-filesystem retained-copy protocol. Never fall back from rename to copy.
  Preserve every source and failed scratch file, bind stage and scratch identities
  in strict action history before media writes, publish without replacement, and
  require fresh source and target verification before commit. Recovery requires
  the same exact roots, recorded identities, reserve, and copy mode. Never adopt
  orphan staging, truncate, overwrite, delete, or offer destructive copy undo.
  Keep committed copy dependencies active over `dups`. Before later coordinator
  execution or sign-off, revalidate the retained source and copy; reports remain
  historical projections. Report filesystem-metadata limitations and zero
  reclaimed space explicitly.

## Package layout and tools

- `src/pymo/organize.py`: recursive collection organization into `pics`,
  `vids`, and root-level non-media files. It protects `dups`.
- `src/pymo/scan.py`: path-private inventory, layout/naming readiness,
  duplicate potential, estimated work, and stable JSON output.
- `src/pymo/validate.py`: standard and full-decode media health reports over
  any collection layout, with path-private JSON, fresh evidence publication,
  and health exit status.
- `src/pymo/rename.py`: deterministic timestamp/descriptor-based media names.
  It protects `dups` and does not claim visual recognition.
- `src/pymo/duplicates/images.py`: exact displayed-pixel duplicate detection.
  It owns only `pics` and `dups/pics`.
- `src/pymo/duplicates/videos.py`: conservative exact decoded-playback
  duplicate detection using FFmpeg/ffprobe. It owns only `vids` and `dups/vids`.
- `src/pymo/duplicates/common.py`: shared duplicate-folder validation,
  collision naming, review destinations, and undo display without combining
  image/video analysis policy.
- `src/pymo/migration/`: fresh stable inventory, directional byte/content
  coverage, multiplicity accounting, and path-private preservation reports.
- `src/pymo/migration/verdict.py`: final layered accounting and human-signoff
  disposition after fresh namespace and file-state revalidation.
- `src/pymo/migration/simulation.py`: counterfactual destination evidence and
  separate review-tree inventory for the explicit without-`dups` mode.
- `src/pymo/image_content.py`: shared exact displayed-pixel normalization used
  by duplicate and migration domains; it owns no discovery, cache, reporting,
  or mutation policy.
- `src/pymo/video_content.py`: shared descriptor-based probe normalization,
  native-tool policy, and strict decoded-playback fingerprinting; it owns no
  discovery, cache, reporting, grouping, or mutation policy.
- `src/pymo/verify_migration.py`: thin coordinator for the public directional
  verification command.
- `src/pymo/migrate.py`: restartable stage coordinator and foreground safe loop
  for a declared baseline/working pair; it owns no child media analysis or
  mutation policy.
- `src/pymo/migration/workflow.py` and
  `src/pymo/migration/coordinator_state.py`: ordered guided-runbook arguments
  and private fail-closed schema-6 restart state respectively.
- `src/pymo/migration/synopsis.py`: the selected aggregate projection shared by
  stable migration-report schema 4 and its human synopsis rendering; it owns no
  media analysis, workflow authority, or persistent output path.
- `src/pymo/migration/preauthorization.py`: strict private unattended-policy
  schema, file safety, binding, and aggregate checkpoint matching; it owns no
  child analysis, transformation, state transition, or quarantine behavior.
- `src/pymo/migration/unattended_binding.py`: strict create-once private
  policy-to-run binding, independent of replaceable restart state; it owns no
  policy authority, child dispatch, or checkpoint transition.
- `src/pymo/correct_extensions.py`: complete discovery, fresh evidence,
  collision planning, reversible apply/undo, and verified truthful-extension
  correction.
- `src/pymo/extension_truth.py`: shared descriptor-based Pillow format and
  confidence-gated ffprobe container evidence without discovery, policy,
  reporting, or mutation ownership.
- `src/pymo/managed_quarantine.py` and `src/pymo/quarantine.py`: exact safe-tree
  evidence, atomic same-filesystem retained movement, append-only lifecycle,
  explicit-target undo/recovery, and the standalone command respectively.
- `src/pymo/action_log.py`: shared append-only mutation journal and guarded
  dependency-aware undo.
- `src/pymo/cache/`: the disposable derived-cache subsystem. Its package facade
  exposes the supported storage API while `service.py`, `hashes.py`,
  `images.py`, `paths.py`, `probes.py`, `validation.py`, `status.py`, `warm.py`,
  `refresh.py`, and `cli.py` own storage, byte observations, displayed-pixel evidence,
  writable-target policy, normalized video structure evidence, validation
  evidence, reporting, reusable population, forced targeted refresh, and
  dispatch respectively.
- `src/pymo/video.py`: shared normalized video structure facts used by exact
  analysis and its derived evidence.
- `src/pymo/classification.py`: shared local content-signature and extension
  fallback policy used by every media-processing command.
- `src/pymo/collection.py`: immutable canonical paths for one collection.
- `src/pymo/logging_config.py`: console logging plus explicitly requested local
  log files.
- `src/pymo/progress.py`: shared elapsed-time, observed-rate, ETA, and heartbeat
  formatting without filenames or persistent state.
- `src/pymo/config.py` and `src/pymo/default_config.toml`: validated shared
  configuration and immutable local safety defaults, including packaged-only
  validation container families that collection configuration cannot redefine.
- `src/pymo/cli.py`: thin unified command dispatcher.

Preserve the four-character collection folder convention: `pics`, `vids`, and
`dups`. Do not blur image/video duplicate ownership. Image behavior must not
depend on video folders, and video behavior must not depend on picture folders.

Avoid mutable module-level state. User-adjustable policy belongs in validated
packaged TOML defaults; fixed collection paths belong in `CollectionLayout`.
Module constants are reserved for explicit on-disk compatibility identifiers
such as schema and fingerprint algorithm versions, with an adjacent
justification. Do not replace clear constants with hidden environment-variable
configuration.

The image finder's exact-pixel matching, keeper selection, readable duplicate
naming, conservative skips, shared-log integration, and undo are approved. Do
not change those core decisions unless the user explicitly requests it.

The video finder must remain strict: whole-file SHA-256 fast path, ffprobe
structural checks, exact decoded frames plus normalized timing and orientation,
exact decoded audio plus timing, conservative unsupported-case skips, streamed
processing, and local-file-only FFmpeg inputs. Perceptual similarity is
report-only future work and must never silently enter the exact move path.

## Development workflow

- Use uv 0.12 or newer for Python environments, dependency resolution, locking,
  command execution, and builds. Commit `uv.lock`.
- Use Hatchling as the build backend and hatch-vcs for Git-tag-derived dynamic
  versions. Keep standard PEP 621 metadata so pip remains compatible.
- Manage Python and development dependencies in `pyproject.toml`; do not add
  requirements files.
- Let uv manage the project `.venv`; Python 3.11 or newer is required.
- Keep FFmpeg/ffprobe as explicit native runtime dependencies rather than
  hiding them behind a Python wrapper. Resolve them only when at least two
  eligible videos require comparison.
- Add or update pytest coverage with every behavior change. Use temporary,
  synthetic, collection-neutral fixtures.
- Follow semantic versioning for compatibility removal. The v0.1 line warns
  before compatibility is removed at a minor-version boundary.
- Real FFmpeg integration tests are required for video behavior; controlled
  unit tests remain useful for safety properties and error paths.
- Run the complete suite before handoff.
- Make ordinary changes on a short-lived branch based on `main`; do not place a
  feature or fix commit directly on `main`. Push the branch, open a pull
  request, and require its unconditional CI `quality-gate` before merge. The
  public repository uses an API-verified no-bypass `main` ruleset that blocks
  deletion and force-pushes and requires an up-to-date pull request with
  resolved conversations. Never weaken or claim a hosted control without GitHub
  API readback. Ordinary branch pushes do not run CI.
  Pull requests and `main` pushes always classify the exact change and publish
  `quality-gate`: documentation-only changes run the lightweight documentation
  and privacy gate, while executable, packaging, toolchain, or workflow changes
  run Ubuntu, pinned Fedora, and macOS. Manual dispatch always runs the full
  platform set. A `v*` tag runs the narrower Linux release workflow only after
  the exact `main` commit has passed. Keep Actions restricted to immutable
  references, read-only tokens, approved actions, and maintainer approval for
  every external contributor. See ADR 0081.
- Name an AI assistant's branch with its own prefix, `claude/<type>/<slug>` or
  `codex/<type>/<slug>`, adding the target version as `<type>/v<x.y.z>-<slug>`
  when the work is scheduled for a release. The merge commit preserves the
  branch name, so attribution stays visible without changing the one-line,
  maintainer-authored commit convention. See ADR 0077.
- Reserve the next free `docs/adrs/` number when a branch starts, claim it in that
  branch's first commit, and name it in the pull request. Re-check the number
  against the target branch immediately before merge and renumber on conflict;
  claiming alone does not prevent two branches selecting the same number.
- Give each release one owner and one reviewer, never two co-owners. The owner
  writes implementation, tests, documentation, and review-ledger resolutions on
  the release branch. The reviewer does not commit to that branch: it reports
  findings through its own channel, and the owner applies them or disputes them
  with evidence. Assign ownership by where the risk sits, not by rotation.
- Each assistant adversarially reviews the other's release before merge by
  default, and the findings are recorded in `docs/CODE_REVIEW.md` on the branch
  under review by its owner. The maintainer may waive a review; record a waived
  review as follow-up debt rather than skipping it silently.
- Settle technical disputes with evidence and tests: a measured or traced result
  outranks an inferred or assumed one, so state which a contested claim is. The
  maintainer is the final product and policy tiebreaker. Record unresolved
  dissent rather than averaging it away, and treat a third restatement of a
  position as an escalation to the maintainer rather than further review.
- Treat `AGENTS.md` as the only authoritative instruction file. A tool-specific
  entry point may identify it as authoritative, state the reading order, and
  link to relevant records, but must not introduce, alter, or duplicate a
  normative requirement; the line is normative versus navigational. Instruct
  every subagent to read `AGENTS.md` and `HANDOFF.md` completely before acting;
  imported context is not inherited.
- Run subprocess-aware coverage for release review with
  `uv run --locked pytest --cov=pymo --cov-report=term-missing`.
- Run Ruff, Black, and mypy before the complete suite. Keep the installed
  pre-commit gate and its locked configuration passing.
- Base performance rates and ETAs on observed work only. Keep aggregate timing
  path-private, preserve stable ordering, and never publish guessed universal
  decode speeds as if they were measurements.
- Use shared progress milestones for completed work: at most ten evenly spaced
  count checkpoints plus genuinely due time reports and one final row. Do not
  force a row after every item; long active-item output belongs to heartbeat
  reporting.
- Keep active-item heartbeats separate from completed-work rate and ETA output.
  Heartbeats report only the active item, completed count, and elapsed time;
  require at least three completed observations before projecting an ETA.
- Report exact-video discovery, probing, fingerprinting, planning, apply, and
  verification durations independently with monotonic, path-private timing.
  Report only stages that execute; dry runs must not imply mutation occurred.
- Preserve exit status 130 for Ctrl-C and final observed runtime reporting for
  interrupted or unexpectedly stopped human-readable commands.
- Keep `README.md`, `HANDOFF.md`, `docs/ROADMAP.md`, `docs/RESEARCH.md`, and
  `docs/CHANGELOG.md` current when a decision changes their claims.
- Record each durable architecture or product decision in one numbered file
  under `docs/adrs/`. Add a superseding ADR instead of rewriting accepted
  history.
- Keep `docs/CODE_REVIEW.md` finding statuses synchronized with the release
  that resolves or explicitly accepts them.
- Keep command entry points as coordinators around explicit discovery,
  analysis, planning, apply, and verification stages. Treat complexity output
  as focused review evidence rather than a blanket commit failure.
- Keep validation traversal, media-specific inspection, execution policy, and
  report construction as separate typed stages; do not reintroduce long
  positional orchestration interfaces.
- Maintain Git history with concise one-line commits and an explicit merge
  boundary per release. Do not configure a new remote or push a release without
  explicit user approval. The approved `origin` is the personal GitHub
  repository recorded in `HANDOFF.md`.

## Current roadmap

`docs/ROADMAP.md` is the authoritative promoted release plan.
`docs/RESEARCH.md` contains uncommitted ideas and open questions. Do not present
research as scheduled work until it is promoted into the roadmap.

Report-only validation is implemented and hardened through version 0.3.3. Full
FFmpeg decoding remains sequential until representative benchmarks justify
bounded native-process concurrency. Any future repair or quarantine behavior
requires a separate ADR and reversible dry-run/action-log design. Local AI
naming remains optional future work only. Version 0.4.0 hardens corruption-
tolerant discovery and validation guidance; corrupt or unsupported media remain
visible findings and never become automatic ignore configuration. Version
0.4.1 requires complete filesystem traversal and version 0.4.2 requires every
enumerated entry to remain inspectable for mutation planning, undo simulation,
duplicate analysis, and organizer verification. Versions 0.4.3 through 0.4.12
build the shared derived-cache foundation, including
separation between the analyzed media root and the writable cache location.
Version 0.5 then adds directional, report-only migration verification. It must
never write to the source and must distinguish byte preservation from exact
displayed-image or decoded-video preservation.
Version 0.5.6 adds confidence-gated video container/extension warnings and
advances validation evidence semantics while retaining historical cache records
as stale, refreshable data.
Version 0.5.7 pluralizes the architecture-decision directory without changing
runtime behavior. Version 0.5.8 completes Apache-2.0 public governance,
contained event-scoped CI, structured issues and private security reporting,
and API-verified no-bypass branch plus immutable-release-tag controls. Version
0.5.9 adds reversible truthful-extension correction between fresh validation
and organization from exact mapped-or-protected packaged policy, with full
image-frame decoding and ambiguous evidence left untouched. Version 0.5.10 adds zero-write migration
simulation without `dups`, and version 0.5.11 coordinates the documented
single-collection baseline/working workflow without rescue copying or automatic
deletion. Version 0.5.12 makes standalone verification and guided setup reject
aliased, nested, unstable, or unresolvable migration roots through the shared
filesystem-identity boundary. Version 0.5.13 reconciles the authoritative
release documentation and begins privacy-preserving workflow trials on existing
real collections without changing product behavior. ADR 0087 originally
promotes a fine-grained operator-experience sequence, ADR 0105 ends version
0.6 at the single-filesystem boundary, and ADR 0108 inserts reviewed
unattended-policy authoring before queue orchestration in version 0.7. Versions
0.6.0 through 0.6.5 build
safe automatic advancement, interactive checkpoints, human and machine
reports, concise resume, and separately pre-authorized unattended execution;
0.6.6 and 0.6.7 separate logging from visibility policy; and 0.6.8 and 0.6.9
separate retained-in-place from same-filesystem duplicate disposition. Version
0.7.0 adds cross-filesystem managed quarantine; 0.7.1 adds reviewed
unattended-policy authoring; 0.7.2 through 0.7.5 build a sequential queue in
manifest, execution, recovery, and reporting steps. Version 0.7.6 adds
read-only collection analysis under ADR 0122. ADR 0125 assigns still-image
coverage to 0.7.7 and GIF coverage to 0.7.8. ADR 0130 assigns CI
reliability to 0.7.9. ADR 0133 defines canonical spellings and verified
protected extension correction in 0.7.10.
Version 0.8 measures before
enabling bounded intra-collection and cross-collection scheduling.
Version 0.6.0 layers safe automatic advancement over the unchanged one-stage
engine and stops at every existing decision boundary. Version 0.6.1 adds
terminal-only, conservative questions at those existing checkpoints, records
review and sign-off decisions in private restart state, and never lets one
answer authorize a later checkpoint. The remaining plan retains its acceptance
order under the revised version slots. Version 0.6.5 adds an explicit
private non-interactive policy bound to the exact version, roots, options,
ordered checkpoint decisions, expected aggregate typed outcomes, stable source
bytes, and the first policy payload digest stored in restart state; missing or
changed authority stops before the transition, and external quarantine remains
human-managed. Version 0.6.8 adds an explicit retained-in-place duplicate
disposition without moving or deleting review files, preserves the existing
external-quarantine confirmation as a separate choice, and advances to fresh
ordinary final evidence only after recording the selected disposition.
Verified copying into an empty destination is planned for 0.9.
Permanent deletion remains outside the plan.
