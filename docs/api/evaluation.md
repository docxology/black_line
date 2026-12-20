# Evaluation

## Model

The [model package](../../src/black_line/model/) makes these types available
through `black_line`, `black_line.model`, and the supported alias
[`black_line.models`](../../src/black_line/models.py).

| Name | Contract |
| --- | --- |
| `BlackPractice`, `PracticeKind` | A practice defines its ID, title, authored practice guidance (`wire`), kind, matching tags, and ordered required labels. Its kind groups related practices. |
| `WorkAttempt`, `EvidenceItem` | An attempt supplies its description, tags, undated evidence labels, and dated evidence occurrences. An evidence item carries a label and an optional date. |
| `BlackAssessment`, `AssessmentStatus` | The overall status and ordered findings, with intake diagnostics, effective review date, registry digest, producing evaluator version, and evidence-declaration context. |
| `PracticeFinding`, `PracticeStatus` | One applicable practice's status and reasons. Practice statuses cover aligned, missing-evidence, and rework outcomes. `OUTSIDE_SCOPE` is an overall assessment status. |
| `EvidenceSurfaces` | The present, missing, and stale required labels for one applicable practice, ordered by that practice's declared requirements. |

## Review configuration and intake

[`evaluate_work(attempt, practices=BLACK_PRACTICES, *, as_of=None,
max_evidence_age_days=None)`](../../src/black_line/evaluator.py) returns a
`BlackAssessment`. `evaluate_with_surfaces` takes the same arguments and
returns the assessment plus its tuple of evidence surfaces. Both use the
same evaluator. `project_finding(surfaces, evidence_declared)` converts one
surface record into a finding using the attempt-wide evidence context.

Pass a review date as a calendar date or ISO date string. `as_of=None` uses
today. The maximum evidence age is a nonnegative integer or `None`, which
disables expiry. Invalid settings raise `TypeError` or `ValueError` before
scoring. Ordered practice iterables are materialized once. A non-iterable
registry raises `TypeError`. A structurally invalid registry or invalid
description yields `NEEDS_REWORK` with intake diagnostics and empty findings
and surfaces. The attempt-wide `evidence_declared` field is `None` when
projection did not run.

The internal [intake module](../../src/black_line/intake.py) normalizes
labels, records malformed, unreadable, or future-dated observations, and
classifies usable dated occurrences against the review window. Undated
declarations count as current and can shadow a dated occurrence of the
same label. A dated occurrence becomes stale when its age exceeds the
window. [Registry validation](../../src/black_line/registry_validation.py)
provides the structural checks shared by assessment and replay.

See the [status semantics and worked example](../usage.md#status-semantics).
[API index](README.md)
