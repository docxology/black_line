# Black Line

**Current source version: 2026.12.29** ([changelog](CHANGELOG.md)) — Daniel Ari Friedman. [Cite current source](CITATION.cff) · [Python API](docs/api/README.md) · [Publication and citation](docs/publication.md)

The last deposited source archive is v0.6.1 ([Zenodo source ZIP](https://doi.org/10.5281/zenodo.24069415)); its DOI is a historical source ZIP reference for v0.6.1 only, not v0.6.2 or a standalone rendered manuscript.

Black Line is a positive operating discipline for concise, inspectable, revisable
research, engineering, and writing. It asks how to make allowed work easier for
another person to inspect and continue after Red Line has answered what must be
refused.

The package contains a versioned practice registry and `evaluate_work`, which
returns `ALIGNED`, `NEEDS_EVIDENCE`, `NEEDS_REWORK`, or `OUTSIDE_SCOPE` from
self-declared tags and evidence. It is a method instrument, not a safety score,
accreditation, or permission mechanism.

Black Line is standalone, and this repository is the whole instrument — see
[standalone guide](docs/standalone.md). Its relationship to the other works of the
line set is stated in
[`docs/manuscript/01b_line_set_relationship.md`](docs/manuscript/01b_line_set_relationship.md)
and documented once for the whole set in the companion `line_set` work,
<https://github.com/docxology/line_set>. The historical four-line core includes
<https://github.com/docxology/red_line>,
<https://github.com/docxology/golden_line>, and
<https://github.com/docxology/white_line>. Those are orientation links: no
companion registry or manuscript is copied here, and nothing in this package
imports, installs, or consults a sibling line project.

![Black Line record-flow architecture: WorkAttempt and dated EvidenceItem intake across 5 tag families, 11-item practice registry and invariants battery, EvidenceSurfaces evaluator and RefreshQueue, and ALIGNED / NEEDS_EVIDENCE / NEEDS_REWORK / OUTSIDE_SCOPE verdicts, replay records, and report envelopes](docs/assets/architecture-overview.svg)

## Documentation

Start with the [documentation index](docs/README.md) for setup, practice
and evidence contracts, API recipes, and manuscript navigation. Use the
[development guide](docs/development.md) to install the locked environment
and run the gates.

## Minimal API use

After setup, run this example from the project root with `uv run python`.

```python
from black_line import WorkAttempt, evaluate_work

assessment = evaluate_work(
    WorkAttempt(
        "Compare two methods for the stated research question",
        tags=frozenset({"research", "analysis"}),
        evidence=frozenset({"question", "scope", "source", "claim"}),
    ),
    as_of="2026-07-18",
    max_evidence_age_days=30,
)
print(assessment.status, assessment.registry_digest)
```

The status is a declaration-coverage prompt, not a truth, safety, or permission
claim. `assessment.registry_digest` pins the practice registry used for the decision;
serialize the result with `canonical_assessment(assessment)`. For replay, retain
an `evaluation_record` with its original declaration, pinned configuration,
registry snapshot, typed surfaces and version; a result alone omits those inputs.
Archive loading rejects duplicate JSON fields rather than choosing a value;
only explicit replay checks the retained outputs against their producing version.

## Witness surfaces and the report envelope

`evaluate_with_surfaces` returns the identical assessment plus one typed
`EvidenceSurfaces` per finding — the practice's present, missing, and stale
required labels as co-present data. The status word is a projection of those
surfaces plus attempt-wide evidence context (`assessment.evidence_declared`);
the surfaces keep what it compresses, so a fully covered practice, a
half-covered one, and an untouched one stay distinguishable under the same
overall status. `assessment_envelope` wraps an assessment in the
cross-instrument report envelope (`line.report-envelope/1.0`): a digest
pointer to the complete canonical assessment plus the instrument's stated
non-claims, for archiving one line's complete report beside reports from the
sibling instruments without ranking, merging, or reinterpreting any of them.
The envelope's `report_ref` identifies the historical result projection, not the
complete `EvaluationRecord`; `evaluation_record_digest` identifies retained
declarations, context, and surfaces.
See the [surface and envelope recipes](docs/usage.md).

`envelope_matches_assessment` checks report correspondence only.
`validate_envelope_contract` separately checks structural identity and required
non-claims. Subject/source/version correspondence needs `envelope_matches_record`;
neither check establishes authenticity. The envelope retains the shared
`line.report-envelope/1.0` wire schema.

## Analytics

`black_line.analytics` provides pure, deterministic derived views over the
same frozen types: `coverage_matrix` (tag reach and declaration burden — on
the live registry `research` reaches 8 practices / 16 required labels while
`data` reaches 1 / 2, across 27 applicable tag-practice cells of 55),
`staleness_profile` (freshness-window sweeps through the real evaluator),
`summarize_assessments` (batch status and open-finding family counts),
`refresh_horizon` (observation-expiry inventory, including non-applicable and
shadowed observations), `effective_refresh_queue` (applicable, unshadowed expiry
with exact predicted surface transitions), and `declaration_status_path` / `no_status_regression` /
`status_rank` for status-transition sweeps. Every sweep calls the real
`evaluate_work`, never a reimplementation, and all views describe declaration
coverage — never quality, safety, or permission. See the [analytics recipes](docs/usage.md).

## Figures

Builders live in `src/black_line/figures/`; `scripts/build_figures.py` is a
thin CLI that writes 15 deterministic manuscript figures plus cover art,
including the analytics-derived tag-practice coverage heatmap, the executed
evidence-decay strips that pin the strict `age > window` staleness rule, the
refresh queue derived from `refresh_horizon`, the seeded permutation lattice
that turns conditional monotonicity from one trace into a sweep, the batch panel
that counts which wires a pinned battery of attempts leaves open, the intake
plate that runs Stage 1 over nine malformed declarations, the detection
matrix that runs the whole invariants battery over eight registries — the
shipped one and one planted defect per check — and the surfaces panel that
draws one `evaluate_with_surfaces` call's typed present/missing/stale surfaces
beside the statuses projected from them. Each figure is
embedded in the manuscript and carries `alt_text`, an `interpretive_claim`, and
an `epistemic_boundary` in `figure_registry.json`; `validate_generated_figures`
compares all of those fields against the builders' declared specs, and the
embed gate requires the image and its caption to reach the manuscript.

In-figure text carries a rendered-size floor. `black_line.figures.legibility`
derives the point size each label prints at from the canvas, the declared embed
width, and the page geometry in `docs/manuscript/config.yaml`, and
`tests/test_legibility.py` fails any figure whose smallest label falls below
6pt.

## Agent skill

`.agents/skills/black-line/SKILL.md` is the project-scoped skill descriptor:
the instrument boundary (what a status is and is never), copy-pasteable
commands, an executed `WorkAttempt -> evaluate_work` worked example, the
analytics surface, gates, and gotchas.

The manuscript's scholarship map distinguishes computational reproducibility
from independent replication, treats openness as a socio-technical practice, and
keeps craft and tacit knowledge outside the evaluator's authority. Its formalism
section carries no hand-written numbers: definitions and propositions are
labeled fenced blocks, the renderer numbers them in document order, and every
cross-reference resolves from the label. The deterministic
figure builder also creates the title-page cover art from the same protocol
semantics, so the visual argument is versioned with the method.

## Rendering

Build the PDF, HTML, and EPUB from the [canonical manuscript](docs/manuscript/README.md)
with the [pinned template render and validation commands](docs/development.md#render-and-validate-the-manuscript).
See [AGENTS.md](AGENTS.md) for the working contract.

## The Line Set

The [current Line Set declaration](https://github.com/docxology/line_set) owns
membership. The instruments remain separate from their reader and the Witness
Register, which co-registers report envelopes without aggregation:

- [Golden Line](https://github.com/docxology/golden_line) — the aspiration and horizon registry
- [Red Line](https://github.com/docxology/red_line) — the cognitive-security registry of self-assessments
- [White Line](https://github.com/docxology/white_line) — the absence and omission ledger
- [Silver Line](https://github.com/docxology/silver_line) — the memory-and-succession instrument
- [Violet Line](https://github.com/docxology/violet_line) — affected-party consent
- [Blue Line](https://github.com/docxology/blue_line) — the stewardship instrument for maintained commitments
- [Green Line](https://github.com/docxology/green_line) — the capacity-under-development instrument
- [Copper Line](https://github.com/docxology/copper_line) — dimensioned finite resource use, outstanding commitments, and attributed burdens
- [Iron Line](https://github.com/docxology/iron_line) — recorded recovery exercises compared with scenario-specific targets
- [The Line Set](https://github.com/docxology/line_set) — the cross-line set reader holding instruments apart
- [The Witness Register](https://github.com/docxology/witness_register) — co-registration without aggregation

Copper's resource quantities are not Black's evidence-label declaration burden.
Iron's recovery comparisons are not Black's clean-rerun or handoff practice and
do not predict recovery success. Membership does not establish installation or
runtime access; no sibling is a runtime dependency.

## Repository standard

- License: see `LICENSE`.
