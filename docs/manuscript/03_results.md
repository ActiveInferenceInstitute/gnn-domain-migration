# Results

Primary evidence is shown in [@fig:results], secondary comparison in [@fig:sensitivity] and gate verification in [@fig:checks].

Local exploratory synthetic checklist/migration pilot for GNN Research Study 25. No remote write or public release occurred.

## Gate checks

- Checklists **74**; repeated-visit sites **16** (all repeated: **True**); region-season split valid: **True** with **45** held-out rows (new regions: **True**, new season: **True**).
- Effort-aware baseline beats opportunistic counts: **True**; equal travel effort: **True**; migration arrivals pinned: **True**; no detections before arrival: **True**.
- Arrival error: adaptive beats opportunistic: **True**; effort-aware estimator beats opportunistic: **True**.

## Held-out checklist prediction

| Model | Held-out log loss | Held-out Brier |
|---|---:|---:|
| opportunistic_counts | 0.7060 | 0.2543 |
| effort_aware_occupancy | 0.5133 | 0.1682 |

Development rows: 29; held-out rows: 45; global smoothed detection rate: 0.3226. Effort-aware weights [intercept, log(effort), day/24]: [-2.827380797, 1.894987202, 1.290560275].

## Arrival estimation under sealed synthetic migration (equal 64 travel effort hours)

True arrivals: 5, 8, 11, 13, 6, 9, 12, 15.

| Policy | Visits | Effort hours | Arrival MAE (days) | Estimates |
|---|---:|---:|---:|---|
| opportunistic_counts | 32 | 64 | 9.25 | [14, 11, 12, 25, 16, 25, 25, 25] |
| effort_aware_occupancy | 32 | 64 | 3.88 | [5, 11, 7, 11, 12, 19, 7, 16] |
| adaptive_sampling | 32 | 64 | 0.88 | [5, 9, 12, 14, 7, 10, 13, 16] |

## Interpretation boundary

Synthetic complete checklists and a sealed synthetic migration benchmark; no eBird data or sensitive locations were downloaded. Effort-aware logistic prediction lowers held-out log loss and Brier score, and effort-aware/adaptive arrival estimates reduce error over opportunistic counts at equal travel effort. Detection is not separated from occupancy in real data here; real arrival claims remain out of scope.
