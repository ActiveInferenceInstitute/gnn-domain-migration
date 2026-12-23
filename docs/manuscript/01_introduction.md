# Introduction

Publish an effort-sensitive atlas using permitted, aggregated observations. Keep detection separate from absence. Test robustness when most observers visit the same accessible sites.

This paper reports **Migration and community science** in the GNN program's Adaptive sensing track at stage `Explore`. The motivating question is: **Did the birds move, or did the observers?** The study tests the comparison "Compare an effort-aware occupancy model, opportunistic counts and adaptive sampling. Hold out regions and seasons. Score checklist prediction on observations and arrival error under known simulated migration." in a bounded local design.

**Research questions and contributions.** The pilot builds: - Pinned synthetic complete checklists across 8 regions × 2 sites, 24-day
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
    grid (0.20–0.80, step 0.05) and per-region arrival threshold binomi It retains all local evidence and reports limitations and release boundaries explicitly.

## Relation to prior work

The study is anchored in the sources recorded with the proposal @anchor25x1 and follows simulation-study, preregistration, FAIR-data and software-citation practice [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. These sources provide domain context and methodological discipline; they do not validate the synthetic pilot or imply field performance.

## Design at a glance

The study design is summarized in [@fig:design].

| Element | Choice |
|:---|:---|
| Question | Did the birds move, or did the observers? |
| Field / program | Earth systems / Adaptive sensing |
| Mechanism | Infer presence, arrival date and detectability from complete checklists, effort and season. Revisit, sample another cell or wait. Prefer calibrated range estimates at fixed travel effort. |
| Comparison | Compare an effort-aware occupancy model, opportunistic counts and adaptive sampling. Hold out regions and seasons. Score checklist prediction on observations and arrival error under known simulated migration. |
| Data | Permitted complete checklists with effort, place and timing covariates plus a synthetic migration benchmark with sealed arrivals. Apply sensitive-location and redistribution restrictions. |

The remainder describes the protocol and methods (Section 2), reports the committed results (Section 3), discusses validity boundaries and next tests (Section 4), and records reproduction and claim provenance (Section 5).
