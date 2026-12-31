# Read a queue report

Version 0.7.5 adds a read-only view of the jobs named in one private
[queue manifest](QUEUE_PLANNING.md). Use the same version of pymo that created
the policies and saved runs. Keep their original locations and roots available.

```bash
pymo queue report "/private-plans/queue.json"
pymo queue report "/private-plans/queue.json" --json
```

In version 0.7.5, the help usage line abbreviates the command to
`pymo report`. Include `queue` as shown above when running it.

Read the first two lines for overall progress, then use the one-based job
numbers to find the corresponding entries in the manifest. For example, if
job 1 is signed off, job 2 stopped during validation and job 3 has no saved
state, the queue is **stopped**. The report shows job 2's stage and exit code.
A check from an earlier stage can be complete even when a later stage failed.
A simulated check describes the hypothetical collection without duplicates.

| Exit | What it means |
| --- | --- |
| 0 | Every declared job has a recorded final sign-off. |
| 1 | A valid report is available. At least one job is unfinished or unsigned. |
| 2 | The report could not be verified. No partial report is emitted. |
| 130 | Interrupted. |

A stopped result takes priority over pending work. A missing state directory
means no saved run at that location. An existing but incomplete directory,
an unreferenced child log, a busy lock, a changed control file or untrusted
evidence prevents the entire report. Keep those records for inspection.
[Recovery](QUEUE_RECOVERY.md) is a separate operation.

## Scope and privacy

Reporting checks filesystem metadata, declarations, policies, acceptance
receipts where required, private state and typed outcomes. It acquires only
existing job locks. It creates no files or directories, starts no child,
reads no media content and grants no permission to change or remove files.
Even a signed-off result describes recorded history. It cannot establish that
the media, retained copies or available space are still as recorded. The
manifest selects the jobs for this report. It does not establish which queue
originally created a job or whether records were removed before inspection.

Output omits paths, names, run identifiers, digests and private messages even
under full visibility. Use shell redirection only if you want a saved report.
The report accepts no apply, retry, selection or file-disclosure options.

## Queue report schema 1

JSON is deterministic for unchanged records. Keys are sorted and the single
object ends with a newline. No timestamp or runtime line is added.

| Field | Contract |
| --- | --- |
| `schema_version`, `kind` | Integer `1` and string `queue-report`. |
| `status` | `stopped` if any job stopped, otherwise `signed-off` if all signed off, otherwise `incomplete`. |
| `counts` | Nonnegative integer counts for `not-started`, `pending`, `stopped`, `unsigned` and `signed-off`. |
| `jobs` | Manifest-order array of objects with integer `ordinal`, one of those five `status` values and `report`. |
| `totals` | Nonnegative integers described below. |
| `scope` | `basis` is `recorded-job-outcomes`. `fresh_evidence`, `deletion_authority` and `physical_storage_reclaimed` are false. |

Each `report` is the [schema 4 migration report](MIGRATION_REPORT.md) or
`null` for an absent state directory. Initialized state with no child attempts
also counts as `not-started` and retains its report. A complete workflow without
a recorded sign-off is `unsigned`. A sign-off may have been pre-authorized.

`totals.jobs` counts every declaration. `child_attempts` includes retries and
`child_duration_milliseconds` sums measured child work, excluding operator wait
time. `status_one_validations_acknowledged` counts reviewed status-one results.
`review_files` and `review_bytes` sum one recorded review estimate or observation
per job using the nested report's storage state. Totals can include preview data.
Unassessed jobs contribute no known bytes. These sums cannot establish unique
content across jobs, physical usage, reclaimed space or required capacity.

Changing a public field, type, allowed value or meaning, including the nested
report contract, requires a new queue report schema version.
