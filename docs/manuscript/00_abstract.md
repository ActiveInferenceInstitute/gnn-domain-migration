# Abstract

**Context.** Migration and community science: did the birds move, or did the observers? This study addresses **Did the birds move, or did the observers?** within the Active Inference Institute GNN program, field: Earth systems.

**Approach.** - Pinned synthetic complete checklists across 8 regions × 2 sites, 24-day
  spring window, with sealed region arrival days `(5,8,11,13,6,9,12,15)` and
  detection probability `1 − exp(−0.45·effort)` after arrival (0 before).
- Region-season split: development = regions 0–3 and days 1–12 (29 rows);
  held-out = all other region-season cells, including new regions and new
  season days (45 rows). **74 checklists**, 16 repeated-visit sites.
- Checklist prediction models:
  - `opportunistic_counts`: site-smoothed detection rate fit on development
    data, ignoring effort and day (prior strength 4; unseen sites fall back to
    global smoothed rate 0.3226).
  - `effort_aware_occupancy`: logistic regression on
    `[intercept, log(effort), day/24]`, batch gradient descent (600 iterations,
    lr 0.1, L2 0.001), fit on development split.
- Arrival estimation under equal travel effort (32 visits × 2 hours = 64 effort
  hours per policy):
  - `opportunistic_counts`: accessibility-weighted visits, first detected day
    (no detection → day 25).
  - `effort_aware_occupancy`: same visits analysed with joint detection-beta
    grid (0.20–0.80, step 0.05) and per-region arrival threshold binomial MLE.
  - `adaptive_sampling`: sequential 2 visits/day, least-recently-visited
    undetected region; stops revisiting after detection; first detected day.
- 8 tests, 5 evidence files (protocol, checklist data, survey results, analysis,
  report), deterministic replay manifest.

**Findings.** - **Gate passes:** repeated-visit sites 16/16; region-season split valid with no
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

**Scope.** Synthetic complete checklists and a sealed synthetic migration benchmark; **no
eBird data, sensitive locations or real observer effort records were
downloaded**. Effort-aware prediction and effort-aware/adaptive arrival
estimation improve on opportunistic counts under equal travel effort, but
detection and occupancy are not identified separately in real data here; real
arrival estimates remain out of scope. See docs/review.md (`docs/review.md`).

**Outlook.** The verified pilot and manuscript provide a reproducible baseline for follow-up analyses under the stated gate and release boundary. See [@fig:design], [@fig:results], [@fig:sensitivity] and [@fig:checks].

**Keywords:** earth systems; paired simulation; evidence registry; reproducibility
