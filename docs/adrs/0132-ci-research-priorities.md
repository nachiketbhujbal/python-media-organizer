# ADR 0132 — Defer further test optimization pending measurements

- Status: Accepted
- Date: 2027-01-01
- Builds on ADRs 0130 and 0131

Keep the current serial platform checks while protected extension
correction and media processing performance take priority. The local
suite improved by about ten seconds in one comparison. The concentration
of runtime in five modules gives us a starting point for profiling.

Revisit the [test performance experiments](../RESEARCH.md#deferred-test-performance-experiments)
if timeouts recur, repeated measurements show a regression, or CI wait
time regularly blocks development. Evaluate runner availability separately.
The four-minute target is exploratory. This decision changes no workflow,
coverage requirement, release criterion or product behavior.
