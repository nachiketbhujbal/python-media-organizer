# Architecture decision records

Each numbered file records one durable project decision. Accepted records are
append-only history: when a decision changes, add a new ADR that supersedes the
old one rather than rewriting why the earlier choice was made.

| ADR | Decision |
| --- | --- |
| [0001](0001-local-first-privacy.md) | Local-first privacy boundary |
| [0002](0002-dry-run-and-no-deletion.md) | Dry-run-first, no-deletion mutations |
| [0003](0003-collection-layout.md) | Fixed collection layout and ownership |
| [0004](0004-jsonl-action-history.md) | Append-only JSONL action history |
| [0005](0005-src-package-and-cli.md) | `src` package and unified CLI |
| [0006](0006-uv-workflow.md) | uv environment and lock workflow |
| [0007](0007-hatchling-vcs-versioning.md) | Hatchling and Git-tag versions |
| [0008](0008-toml-configuration.md) | Validated TOML configuration |
| [0009](0009-privacy-conscious-logging.md) | Privacy-conscious Python logging |
| [0010](0010-deterministic-renaming.md) | Deterministic non-AI renaming |
| [0011](0011-exact-image-matching.md) | Exact displayed-pixel image matching |
| [0012](0012-strict-video-matching.md) | Strict local FFmpeg video matching |
| [0013](0013-disposable-sqlite-cache.md) | Disposable SQLite fingerprint cache |
| [0014](0014-read-only-scan.md) | Read-only collection scan |
| [0015](0015-bounded-concurrency.md) | Bounded measured concurrency |
| [0016](0016-semantic-versioning.md) | Semantic compatibility boundaries |
| [0017](0017-quality-toolchain.md) | Ruff, Black, mypy, and pre-commit |
| [0018](0018-synthetic-test-data.md) | Synthetic, collection-neutral tests |
| [0019](0019-report-only-validation.md) | Report-only validation first |
| [0020](0020-posix-platform-boundary.md) | Current POSIX platform boundary |
| [0021](0021-atomic-no-replace-moves.md) | Atomic no-replace file moves |
| [0022](0022-bind-analysis-to-file-state.md) | Stable file state for exact analysis |
| [0023](0023-fail-closed-on-invalid-derived-cache.md) | Fail closed on invalid derived cache |
| [0024](0024-resolve-native-tools-only-when-needed.md) | Lazy native-tool resolution |
| [0025](0025-omit-changing-files-from-scan.md) | Omit changing files from scan reports |
| [0026](0026-interruption-exit-and-runtime.md) | Interruption exit and runtime reporting |
| [0027](0027-staged-command-orchestration.md) | Explicit command stages and shared duplicate policy |
| [0028](0028-subprocess-aware-test-coverage.md) | Subprocess-aware test coverage |
| [0029](0029-standard-and-full-validation-profiles.md) | Standard and full validation profiles |
| [0030](0030-path-private-validation-reports.md) | Path-private validation reports |
| [0031](0031-validation-health-exit-status.md) | Validation health exit status |
| [0032](0032-sequential-full-video-validation.md) | Sequential full video validation |
| [0033](0033-minimize-native-validation-output.md) | Minimized native validation output |
| [0034](0034-changing-input-precedes-corruption.md) | Changing input precedes corruption findings |
| [0035](0035-report-discovery-failures.md) | Validation discovery failures are health findings |
| [0036](0036-staged-validation-orchestration.md) | Staged validation orchestration |
| [0037](0037-descriptor-pinned-validation-reads.md) | Descriptor-pinned validation reads |
| [0038](0038-repository-documentation-map.md) | Repository documentation map |
| [0039](0039-small-cohesive-releases.md) | Small cohesive release tags |
| [0040](0040-complete-ordered-scan-recommendations.md) | Complete ordered scan recommendations |
| [0041](0041-continuous-integration-quality-gate.md) | Continuous-integration quality gate |
| [0042](0042-feature-branch-merge-policy.md) | Feature-branch merge policy |
| [0043](0043-portable-descriptor-classification.md) | Portable descriptor-backed classification |
| [0044](0044-private-repository-actions-budget.md) | Private-repository Actions budget |
| [0045](0045-descriptor-pinned-video-duplicate-reads.md) | Descriptor-pinned video duplicate reads |
| [0046](0046-private-free-main-protection-prerequisite.md) | Private-Free main-protection prerequisite |
| [0047](0047-descriptor-pinned-image-duplicate-reads.md) | Descriptor-pinned image duplicate reads |
| [0048](0048-descriptor-pinned-sqlite-cache-reads.md) | Descriptor-pinned SQLite cache reads |
| [0049](0049-locked-atomic-sqlite-cache-writes.md) | Locked atomic SQLite cache writes |
| [0050](0050-stable-progress-cadence.md) | Stable progress cadence |
| [0051](0051-distinct-heartbeats-and-eta-confidence.md) | Distinct heartbeats and ETA confidence |
| [0052](0052-path-private-stage-timing.md) | Path-private stage timing |
| [0053](0053-explicit-cache-activity-reporting.md) | Explicit cache activity reporting |
| [0054](0054-path-private-duplicate-summaries.md) | Path-private duplicate summaries |
| [0055](0055-default-console-timestamps.md) | Default console timestamps with an explicit opt-out |
| [0056](0056-retain-roadmap-release-ledger.md) | Retained roadmap release-status ledger |
| [0057](0057-directional-migration-verification.md) | Directional migration preservation proof |
| [0058](0058-corruption-findings-are-not-ignore-policy.md) | Corruption findings remain visible evidence |
| [0059](0059-fail-closed-filesystem-discovery.md) | Fail closed on incomplete filesystem discovery |
| [0060](0060-require-enumerated-entry-integrity.md) | Require integrity for every enumerated entry |
| [0061](0061-versioned-shared-cache-schema.md) | Versioned shared derived-cache schema |
| [0062](0062-read-only-cache-status.md) | Read-only derived-cache status |
| [0063](0063-explicit-video-cache-warming.md) | Explicit exact-video cache warming |
| [0064](0064-stable-whole-file-hash-observations.md) | Exact-state whole-file hash reuse |
| [0065](0065-cohesive-package-boundaries.md) | Cohesive package boundaries |
| [0066](0066-cache-normalized-video-probes.md) | Cache normalized video probes |
| [0067](0067-cache-displayed-pixel-fingerprints.md) | Cache displayed-pixel fingerprints |
| [0068](0068-shared-cache-input-policy.md) | Shared cache input policy |
| [0069](0069-unified-cache-warming.md) | Unified image and video cache warming |
| [0070](0070-fresh-validation-evidence.md) | Fresh validation evidence |
| [0071](0071-explicit-validation-reuse.md) | Explicit validation evidence reuse |
| [0072](0072-targeted-cache-refresh.md) | Targeted derived-cache refresh |
| [0073](0073-directional-fresh-byte-coverage.md) | Fresh directional byte coverage |
| [0074](0074-layer-exact-displayed-image-coverage.md) | Layer exact displayed-image coverage |
| [0075](0075-layer-strict-decoded-video-coverage.md) | Layer strict decoded-video coverage |
| [0076](0076-final-layered-preservation-verdict.md) | Fresh final layered preservation verdict |
| [0077](0077-multi-assistant-coordination.md) | Multi-assistant repository coordination |
| [0078](0078-non-media-content-outranks-media-extension.md) | Non-media content outranks a media extension |
| [0079](0079-confident-container-extension-truthfulness.md) | Confident container and extension truthfulness |
| [0080](0080-plural-architecture-decision-directory.md) | Plural architecture-decision directory |
| [0081](0081-public-governance-and-contained-ci.md) | Public governance and contained continuous integration |
| [0082](0082-reversible-truthful-extension-correction.md) | Reversible truthful-extension correction |
| [0083](0083-simulate-preservation-without-duplicate-review-tree.md) | Simulated preservation without the duplicate review tree |
| [0084](0084-guided-single-collection-migration.md) | Guided single-collection migration |
| [0085](0085-filesystem-identity-migration-roots.md) | Filesystem-identity migration roots |
| [0086](0086-authoritative-release-documentation.md) | Authoritative release documentation and operational evidence |
| [0087](0087-operator-first-migration-roadmap.md) | Operator-first version 0.6 migration roadmap |
| [0088](0088-safe-migration-operator-loop.md) | Foreground safe migration operator loop |
| [0089](0089-interactive-migration-checkpoints.md) | Conservative interactive migration checkpoints |
| [0090](0090-post-tag-release-truth-reconciliation.md) | Post-tag release-truth reconciliation |
| [0091](0091-typed-human-migration-synopsis.md) | Typed human migration synopsis |
| [0092](0092-v0.6.2-release-truth.md) | V0.6.2 post-tag release truth |
| [0093](0093-explicit-private-migration-resume.md) | Explicit private migration resume |
| [0094](0094-v0.6.3-release-truth.md) | V0.6.3 post-tag release truth |
| [0095](0095-stable-migration-report-artifact.md) | Stable migration report artifact |
| [0096](0096-v0.6.4-release-truth.md) | V0.6.4 post-tag release truth |
| [0097](0097-pre-authorized-unattended-migration.md) | Pre-authorized unattended migration |
| [0098](0098-v0.6.5-release-truth.md) | V0.6.5 post-tag release truth |
| [0099](0099-separate-logging-surfaces-and-levels.md) | Separate logging surfaces and levels |
| [0100](0100-v0.6.6-release-truth.md) | V0.6.6 post-tag release truth |
| [0101](0101-visibility-and-privacy-profiles.md) | Visibility and privacy profiles |
| [0102](0102-v0.6.7-release-truth.md) | V0.6.7 post-tag release truth |
| [0103](0103-retained-in-place-duplicate-disposition.md) | Retained-in-place duplicate disposition |
| [0104](0104-v0.6.8-release-truth.md) | V0.6.8 post-tag release truth |
| [0105](0105-end-v0.6-at-single-filesystem-operation.md) | End version 0.6 at single-filesystem operation |
| [0106](0106-same-filesystem-managed-quarantine.md) | Same-filesystem managed quarantine |
| [0107](0107-v0.6.9-release-truth.md) | V0.6.9 post-tag release truth |
| [0108](0108-author-reviewed-unattended-policies-before-queues.md) | Author reviewed unattended policies before queues |
| [0109](0109-migration-readiness-and-manual-retirement.md) | Migration readiness and manual retirement |
| [0110](0110-cross-filesystem-retained-copy.md) | Cross-filesystem retained copy |
| [0111](0111-v0.7.0-release-truth.md) | Version 0.7.0 release truth after publication |
| [0112](0112-target-local-policy-authoring.md) | Target-local policy authoring |
| [0113](0113-v0.7.1-release-truth.md) | Version 0.7.1 release truth after publication |
| [0114](0114-read-only-queue-manifest-planning.md) | Read-only queue manifest planning |
| [0115](0115-v0.7.2-release-truth.md) | Version 0.7.2 release truth after publication |
| [0116](0116-sequential-queue-execution.md) | Sequential queue execution |
| [0117](0117-v0.7.3-release-truth.md) | Version 0.7.3 release truth after publication |
| [0118](0118-explicit-queue-recovery.md) | Explicit queue recovery |
| [0119](0119-v0.7.4-release-truth.md) | Version 0.7.4 release truth after publication |
| [0120](0120-queue-synopsis.md) | Historical queue reports |
| [0121](0121-v0.7.5-release-truth.md) | Version 0.7.5 release evidence and review pause |
| [0122](0122-collection-analysis.md) | Read-only collection analysis |
| [0123](0123-v0.7.6-release-truth.md) | Version 0.7.6 release evidence and review boundary |
| [0124](0124-exact-video-performance-direction.md) | Exact video hashing and bounded parallel work |
| [0125](0125-image-coverage-before-performance.md) | Image coverage before performance and the release map through 1.0 |
| [0126](0126-still-image-coverage.md) | Still-image validation, JPEG aliases and finder coverage |
| [0127](0127-v0.7.7-release-truth.md) | Version 0.7.7 release evidence and distribution checks |
| [0128](0128-gif-playback.md) | Complete GIF decoding, comparison and naming boundaries |
| [0129](0129-v0.7.8-release-truth.md) | Version 0.7.8 release and installed GIF checks |
| [0130](0130-ci-efficiency.md) | Hosted CI timing, fixtures and real cross-filesystem checks |
| [0131](0131-v0.7.9-release-truth.md) | Version 0.7.9 release, CI timings and installation |
| [0132](0132-ci-research-priorities.md) | Priorities and criteria for revisiting test performance |
| [0133](0133-canonical-extensions.md) | Canonical extensions and verified protected-name correction |
| [0134](0134-v0.7.10-release-truth.md) | Version 0.7.10 release, APFS checks and installation |
| [0135](0135-synthetic-video-benchmarks.md) | Synthetic video measurement and evidence boundaries |
| [0136](0136-v0.8.0-release-truth.md) | Version 0.8.0 release, benchmark boundaries and installation |
| [0137](0137-streaming-video-sha256.md) | Single-worker frame SHA-256, timing and strict decode cache boundary |
| [0138](0138-v0.8.1-release-truth.md) | Version 0.8.1 release, cache upgrade and installation |
