# Protocol, review and gate disposition

- **Question:** Did the birds move, or did the observers?
- **Pinned synthetic protocol:** 8 regions × 2 sites, 24 days, sealed arrivals
  `(5,8,11,13,6,9,12,15)`, detection `1−exp(−0.45·effort)` after arrival;
  74 synthetic complete checklists; development split = regions 0–3 & days
  1–12 (29 rows), held-out = 45 rows including new regions and new season.
  Checklist models: site-smoothed opportunistic rate (ignores effort/day) vs
  logistic effort-aware occupancy `[1, log(effort), day/24]`. Arrival surveys:
  32 visits × 2 h = 64 effort hours per policy; opportunistic first-detection,
  effort-aware joint beta/arrival-threshold MLE on same visits, and adaptive
  sequential sampling of least-recently-visited undetected regions.
- **Gate satisfied locally:** repeated visits at all 16 sites; region-season
  split valid/no leakage; effort-aware logistic beats opportunistic counts on
  log loss and Brier; equal effort; pinned arrivals; zero pre-arrival
  detections; adaptive and effort-aware arrival errors beat opportunistic;
  deterministic replay.
- **Findings:** held-out log loss .5133 vs .7060 (Brier .1682 vs .2543);
  arrival MAE 9.25 opportunistic, 3.88 effort-aware threshold (fitted beta .6),
  0.88 adaptive, all at equal 64 travel effort hours.
- **Out of scope:** eBird checklists, sensitive-location handling, observer skill
  and detectability heterogeneity, distance sampling, multiple seasons and
  confidence intervals for arrival estimates.
- **Boundary:** synthetic protocol only; no remote/public/archive action; prior
  receipts preserved.
