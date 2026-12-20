# Project tooling

## Registry and version

[`BLACK_PRACTICES`, `PRACTICE_TAG_VOCABULARY`, and
`registry_ids()`](../../src/black_line/registry.py) provide the shipped practice
tuple, reviewed tag vocabulary, and IDs in declaration order. The package
exports [`__version__`](../../src/black_line/version.py). Native tests bind
that marker and package metadata to the [manuscript configuration](../manuscript/config.yaml).

The [invariant module](../../src/black_line/invariants.py) exposes
`RegistryCheck` outcomes with a name, pass flag, and detail.
`all_invariants(practices=BLACK_PRACTICES)` returns the structural suite and
`invariants_hold(practices=BLACK_PRACTICES)` summarizes whether it passed.

| Check | Property |
| --- | --- |
| `check_practice_ids_distinct` | Practice ID uniqueness. |
| `check_practice_fields_populated` | Required practice text is present and usable. |
| `check_practice_tags_reachable` | Practice tags can match the evaluator's reviewed vocabulary. |
| `check_practice_kind_valid`, `check_kind_coverage` | Kind assignments are typed and the registry represents every expected kind. |
| `check_evidence_labels_matchable` | Required evidence labels match the normalization contract. |
| `check_registry_digest_computable` | The registry can be canonically serialized and fingerprinted. |

See [Registry invariants](../invariants.md) for the planted-defect test
design and its scope.

## Generated assets and claim metadata

The [figure package](../../src/black_line/figures/) owns `FIGURE_SPECS`
and `build_figures(project_root=None)`. The builder writes SVG/PNG assets
and the JSON figure registry under `output/figures/` and returns generated
PNG paths. [`validate_generated_figures(project_root=None)`](../../src/black_line/figures/validate.py)
returns the contract errors, checking files, version, figure descriptions,
and manuscript/cover bindings. The [legibility code](../../src/black_line/figures/legibility.py)
checks the printed figure text against the configured page geometry and
embed dimensions.

[`formalism_ledger.build_ledger()`](../../src/black_line/formalism_ledger.py)
writes the tracked `data/formalism_claim_ledger.json` and returns a summary
line. It derives its rows from manuscript declarations and package-generated
values. See the [claim ledger](../claims.md) for the meaning of those rows.

## Local commands

The [script directory](../../scripts/README.md) documents the invocation
of each command. The shared argument guard exits with status 2 for any
option or operand. The [development guide](../development.md) supplies
the native and publication gate sequence.

| Command | Effect |
| --- | --- |
| `scripts/build_figures.py` | Writes the SVG, PNG, cover, and registry outputs and reports the generated count. |
| `scripts/check_figures.py` | Reports the figure mirror checks and exits 1 on contract drift. |
| `scripts/check_registry.py` | Prints each structural result plus the registry summary and exits 1 on a failed invariant. |
| `scripts/gen_formalism_ledger.py` | Rewrites the formalism claim ledger from current sources and prints the generator summary. Review the resulting tracked diff before retaining it. |

[API index](README.md)
