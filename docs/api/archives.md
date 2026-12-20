# Archives, replay, and transport

## Assessment and registry forms

[`canonical_assessment(assessment)`](../../src/black_line/serialization.py)
serializes the retained assessment payload. `assessment_digest(assessment)`
identifies the canonical UTF-8 bytes used by an envelope's report reference.
The compatibility payload omits fields added later to the Python assessment.
Use an evaluation record when preservation of that later context or the
original declarations matters.

`canonical_registry(practices)` serializes practice content in a stable
order and `registry_digest(practices)` describes those exact canonical bytes.
Keep the producing registry separately when a caller saves only an assessment.

## Replay

[`EvaluationRecord` and `REPLAY_SCHEMA`](../../src/black_line/replay.py)
describe `black_line.evaluation-record/1.0`. `evaluation_record(attempt,
practices=BLACK_PRACTICES, *, as_of, max_evidence_age_days=None, subject_id="",
source_snapshot_refs=())` retains the supplied declaration and effective
configuration, ordered registry, producing version, assessment, evidence
surfaces, and normalized intake context. Supported archive intake is
described in [Replay records and migration](../usage.md#replay-records-and-migration).

| Operation | Result |
| --- | --- |
| `canonical_evaluation_record(record)`, `evaluation_record_digest(record)` | Canonical JSON and a digest of its UTF-8 representation. |
| `load_evaluation_record(serialized)` | Parses and validates the supported JSON schema. Invalid field types, duplicate fields, or a mismatched registry digest are rejected. |
| `replay_evaluation_record(record)` | Recomputes the assessment and surfaces and compares the entire retained record. A different installed evaluator version or a recomputation mismatch raises `ValueError`. |

## Envelopes

[`AssessmentEnvelope`, `BLACK_LINE_ID`, `ENVELOPE_SCHEMA`, and
`SCOPE_AND_NONCLAIMS`](../../src/black_line/envelope.py) define the Black Line
transport record in `line.report-envelope/1.0`. `assessment_envelope(assessment,
subject_id="", source_snapshot_refs=(), *, strict=False)` wraps the
assessment reference and status together with date, version, registry digest,
and caller-supplied context. `canonical_envelope(envelope)` returns its
serialized JSON.

| Check | Evidence provided |
| --- | --- |
| `validate_envelope_contract(envelope)` | Returns `EnvelopeValidation` with `passed`, `EnvelopeDiagnostic` items, and explicitly unverified caller context. Construction with `strict=True` raises `ValueError` if this structural check fails. |
| `envelope_matches_assessment(envelope, assessment)` | Compares assessment reference, status, date, and registry digest. |
| `envelope_matches_record(envelope, record)` | Requires a valid envelope and assessment correspondence, and compares version, subject, and source references with the retained evaluation record. |

These checks compare supplied records and their structure. The caller
retains original source material and determines the authority and quality
of that evidence. [API index](README.md)
