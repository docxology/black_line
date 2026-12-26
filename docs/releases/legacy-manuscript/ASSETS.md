# Legacy manuscript reference assets

[`02_method.md`](02_method.md) and [`03b_formalism.md`](03b_formalism.md) are
byte-preserved historical snapshots from the earlier root `manuscript/` layout.
Their original relative references use paths such as `../output/figures/...`
and `../docs/claims.md` that do not resolve from this directory. The snapshots
are not byte-edited to repair those links; this page records the mapping from
each archived reference to the current repository target.

Figures are produced by
[`scripts/build_figures.py`](../../../scripts/build_figures.py) under the
repository root and are not tracked; run the builder before inspecting the
generated PNGs. The claim ledger is the current tracked
[`docs/claims.md`](../../../docs/claims.md).

| Legacy reference in snapshot | Current repository target | Kind |
| --- | --- | --- |
| `../output/figures/black_claim_layers.png` | `output/figures/black_claim_layers.png` | generated figure (`fig:black-claim-layers`) |
| `../docs/claims.md` | `docs/claims.md` | tracked claim ledger |
| `../output/figures/black_status_path.png` | `output/figures/black_status_path.png` | generated figure (`fig:black-status-path`) |
| `../output/figures/black_surfaces_panel.png` | `output/figures/black_surfaces_panel.png` | generated figure (`fig:black-surfaces-panel`) |
| `../output/figures/black_intake_notes.png` | `output/figures/black_intake_notes.png` | generated figure (`fig:black-intake-notes`) |
| `../output/figures/black_invariant_detection.png` | `output/figures/black_invariant_detection.png` | generated figure (`fig:black-invariant-detection`) |

The [maintained manuscript](../../manuscript/README.md) uses the current
`../../output/figures/<name>.png` embeds checked by the artifact gate. The
repository link-integrity check in
[`tests/test_standalone_contract.py`](../../../tests/test_standalone_contract.py)
treats only the references documented in the table above as archival
exceptions, verifies each figure target against the current figure registry,
and verifies the claim ledger target exists.
