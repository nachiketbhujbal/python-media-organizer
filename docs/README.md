# Project documentation

The repository root contains the package overview and the operational files
needed by coding agents. Durable engineering documentation lives here:

- [Roadmap](ROADMAP.md) — promoted releases, status, and acceptance criteria.
- [Changelog](CHANGELOG.md) — behavior that has shipped.
- [Research](RESEARCH.md) — evaluated products, open questions, and ideas that
  do not yet have a committed release.
- [Video benchmarks](BENCHMARKS.md) — [synthetic measurements](RESEARCH.md#080-synthetic-measurements)
  and [0.8.0 release verification](adrs/0136-v0.8.0-release-truth.md).
- [Streaming video SHA-256](RESEARCH.md#081-single-worker-measurements) —
  single-worker results and [0.8.1 release verification](adrs/0138-v0.8.1-release-truth.md).
- [Adversarial code review](CODE_REVIEW.md) — findings and their resolution
  history.
- [Contributing and releases](CONTRIBUTING.md) — local gates, branches, CI, and
  release procedure.
- [Production migration runbook](MIGRATION.md) — the collection-by-collection
  baseline, transformation, verification, quarantine, and sign-off sequence.
- [Cross-filesystem retained copying](QUARANTINE_COPY.md) — released copy and recovery contract.
- [Stable migration report](MIGRATION_REPORT.md) — schema 4 invocation,
  compatibility, privacy, and authority boundaries for `migrate --json`.
- [Pre-authorized unattended policy](MIGRATION_POLICY.md) — schema 4 private
  authority, file-safety, checkpoint, and resume boundaries.
- [Architecture](ARCHITECTURE.md) — package boundaries and allowed dependency
  direction.
- [Architecture decisions](adrs/README.md) — one durable decision per record.

Version 0.5.8 adds the selected Apache-2.0 license at the repository root so
hosting sites and package consumers can discover it reliably. ADR 0081 records
the public-governance and contained-CI decision plus the controlled early public
bootstrap. Branch, tag, workflow, and external-contributor controls are active;
issue and private-security intake follow the versioned files onto `main`.
Version 0.5.9 adds reversible truthful-extension correction;
ADR 0082 records its fresh-evidence, packaged-policy, journal, and ambiguity
boundaries.
Version 0.5.10 adds zero-write preservation simulation without destination
`dups`; ADR 0083 records its full physical inventory, filtered comparison,
explicit simulated-verdict, and post-quarantine verification boundaries.
Version 0.5.11 adds guided single-collection migration; ADR 0084 records its
one-stage execution, private restart/log state, explicit apply and validation
acknowledgement checkpoints, external-quarantine stop, and fresh final-proof
boundaries.
Version 0.5.12 hardens shared migration-root identity; ADR 0085 records its
alias-resistant, stable existing-root boundary. Version 0.5.13 reconciles the
current documentation with the verified 0.5.12 release and records
privacy-preserving real-collection workflow trials as the next product phase;
ADR 0086 records that documentation and evidence boundary.
The resulting operational evidence promotes an operator-first version 0.6
sequence; ADR 0087 records its original fine-grained progression, and ADR 0105
ends version 0.6 at same-filesystem operation before continuing
cross-filesystem movement and queue execution in version 0.7.
ADR 0108 inserts reviewed unattended-policy authoring at version 0.7.1
before queue execution. Version 0.6.0 adds only the foreground safe operator
loop; ADR 0088 records its automatic-success and explicit-checkpoint
boundaries. Version 0.6.1 adds the explicit terminal-only interactive selector;
ADR 0089 records its conservative per-question consent and private resume-state
boundaries.
Version 0.6.8 adds retained-in-place duplicate disposition; ADR 0103 records
its no-move, no-delete, no-storage-reclamation, and fresh-final-evidence
boundaries. Version 0.6.9 adds reversible same-filesystem managed quarantine;
ADR 0106 records its atomic no-replace, journal, undo, and fresh-verification
boundaries, and ADR 0107 records its post-tag release truth. ADR 0105 records
the version 0.6 and 0.7 boundary. [ADR 0125](adrs/0125-image-coverage-before-performance.md)
places image coverage before the performance line in 0.8.
[ADR 0126](adrs/0126-still-image-coverage.md) defines still-image coverage.
[ADR 0127](adrs/0127-v0.7.7-release-truth.md) records the 0.7.7 release checks.
[ADR 0128](adrs/0128-gif-playback.md) defines GIF coverage. [ADR 0129](adrs/0129-v0.7.8-release-truth.md)
records the verified 0.7.8 release.
[ADR 0130](adrs/0130-ci-efficiency.md) assigns CI work to 0.7.9 and
protected-extension review to 0.7.10.
[ADR 0131](adrs/0131-v0.7.9-release-truth.md) records the release checks.
[ADR 0133](adrs/0133-canonical-extensions.md) defines canonical suffixes,
the preservation option and narrow HEIC/HEIF name correction.
[ADR 0134](adrs/0134-v0.7.10-release-truth.md) records the release checks.
See the [release map](ROADMAP.md#release-map) for subsequent milestones.

[POLICY_AUTHORING.md](POLICY_AUTHORING.md) describes the released v0.7.1
planning, review, acceptance and authored authority contracts.

[ADR 0113](adrs/0113-v0.7.1-release-truth.md) records v0.7.1 publication and
installation evidence. Version 0.7.2 implements
[read-only queue planning](QUEUE_PLANNING.md) under
[ADR 0114](adrs/0114-read-only-queue-manifest-planning.md).

[ADR 0115](adrs/0115-v0.7.2-release-truth.md) records its verified publication
and installation.

Version 0.7.3 adds [sequential queue execution](QUEUE_EXECUTION.md)
under [ADR 0116](adrs/0116-sequential-queue-execution.md), with explicit apply,
isolated new job state and first-unhandled-outcome stopping.
[ADR 0117](adrs/0117-v0.7.3-release-truth.md) records its verified publication
and installation.

Version 0.7.4 adds [explicit queue recovery](QUEUE_RECOVERY.md) under
[ADR 0118](adrs/0118-explicit-queue-recovery.md), preserving completed jobs and
refusing unresolved partial work.
[ADR 0119](adrs/0119-v0.7.4-release-truth.md) records its verified publication,
tagged artifacts and installation.

Version 0.7.5 adds the [queue report](QUEUE_REPORT.md) under
[ADR 0120](adrs/0120-queue-synopsis.md).
[ADR 0121](adrs/0121-v0.7.5-release-truth.md) records the verified release and review pause.
