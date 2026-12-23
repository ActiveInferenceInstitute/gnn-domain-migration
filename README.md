# Migration and community science: did the birds move, or did the observers?

**Status: unreleased research preprint; no DOI assigned.** Publication-ready manuscript for Migration and community science in the Active Inference Institute GNN domain series, with the verified pilot code, pinned evidence, tests, historical receipt, six-chapter manuscript and tracked PDF, HTML and offline receipt.

## Question

Did the birds move, or did the observers?

## Findings

- **Gate passes:** repeated-visit sites 16/16; region-season split valid with no
  leakage and both new regions and new season held out; effort-aware baseline
  beats opportunistic counts; equal travel effort; arrivals pinned; zero
  detections before arrival; arrival error improvements pass.
- **Held-out checklist prediction:** opportunistic counts log loss **0.7060** /
  Brier **0.2543**; effort-aware occupancy log loss **0.5133** / Brier
  **0.1682**.
- **Arrival MAE (days, equal 64 effort hours):** opportunistic counts **9.25**
  (estimates `[14,11,12,25,16,25,25,25]`); effort-aware threshold model **3.88**
  (`[5,11,7,11,12,19,7,16]`, fitted beta 0.6); adaptive sampling **0.88**
  (`[5,9,12,14,7,10,13,16]`).
- Full tables: evidence/report.md (`evidence/report.md`), analysis.json (`evidence/analysis.json`).

## Reproduce

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
PYTHON=python3.15 sh run.sh evidence
PYTHON=python3.15 sh run.sh paper   # requires TEMPLATE_ROOT pinned Template checkout
```

`sh run.sh check` runs the pilot tests plus publication checks. `sh run.sh evidence` verifies the committed evidence manifest and source hashes. The tracked artifacts are `paper/gnn-domain-migration.pdf`, `paper/gnn-domain-migration.html` and `paper/receipt.json`.

## Scope and boundary

Publish an effort-sensitive atlas using permitted, aggregated observations. Keep detection separate from absence. Test robustness when most observers visit the same accessible sites.

See `docs/review.md` and `docs/claims.md` for limitations and claim provenance. Data and software provenance follow citation and FAIR-data practice.
