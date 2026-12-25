# Descriptive analysis

These [analytics](../../src/black_line/analytics.py) describe declaration
coverage under the supplied registry and review configuration. The freshness
sweep and label paths call the evaluator to obtain statuses.

| Name | Result |
| --- | --- |
| `coverage_matrix(practices=BLACK_PRACTICES)` | `TagCoverage` rows with the practices and evidence requirements selected by each tag present in the supplied registry. |
| `staleness_profile(attempt, windows, *, practices=BLACK_PRACTICES, as_of=None)` | A `StalenessPoint` per input window, using the same attempt and review date. |
| `declaration_status_path(description, tags, labels, *, practices=BLACK_PRACTICES, as_of=None, max_evidence_age_days=None)` | An initial empty-declaration status followed by the status after each label is added. A move from empty to partial evidence can move from `NEEDS_EVIDENCE` to `NEEDS_REWORK`. |
| `status_rank(status)`, `DECLARATION_STATUS_ORDER`, `no_status_regression(statuses)` | Ranks `NEEDS_REWORK`, `NEEDS_EVIDENCE`, and `ALIGNED` in increasing order and checks a sequence against that order. Ranking `OUTSIDE_SCOPE` raises `ValueError`. |
| `summarize_assessments(assessments, practices=BLACK_PRACTICES)` | An `AssessmentSummary` of status and open-finding counts. It preserves registry partitions and verifies kind attribution only where the supplied registry matches the assessment's digest. |

## Expiry and exclusions

`refresh_horizon(attempt, *, practices=BLACK_PRACTICES, as_of,
max_evidence_age_days)` lists eligible evidence occurrences as
`RefreshHorizonItem` records. Each record exposes the last fresh and first
stale dates and days remaining. The inventory can include labels that
have no effect on the currently applicable findings.

`refresh_horizon_omissions` accepts the same arguments and returns
`OmittedEvidence` records with an occurrence index and reason.
The exported reasons `OMISSION_UNDATED`, `OMISSION_STALE`,
`OMISSION_UNREQUIRED`, `OMISSION_FUTURE`, and `OMISSION_UNREADABLE`
cover common input dispositions. The inventory can also report malformed
input, disabled expiry, and dates outside the representable calendar.

`effective_refresh_queue` accepts the same arguments and returns a
`RefreshQueue` of scheduled expiry items and explanations for exclusions.
It accounts for applicability and declarations of the same label. An item
survives only where the evaluator predicts a change in at least one practice's
typed evidence surfaces. A blocking description or a registry with structural
defects fails closed: no items are scheduled and every dated occurrence is an
omission with reason `blocking_description` or `registry_defects`.

See the [analytics recipes](../usage.md#analytics-recipes) and
[refresh horizon examples](../usage.md#refresh-horizon). [API index](README.md)
