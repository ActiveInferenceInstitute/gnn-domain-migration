# Discussion

## What the evidence supports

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

The comparison is bounded by the recorded gate and release boundary: Publish an effort-sensitive atlas using permitted, aggregated observations. Keep detection separate from absence. Test robustness when most observers visit the same accessible sites.

## Relation to prior work and program context

The anchors recorded for this study @anchor25x1 provide the domain framing; methodological and provenance practice follows [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. The pilot does not claim empirical or field validation beyond its synthetic or constructed fixtures.

## Threats to validity and limitations

Synthetic complete checklists and a sealed synthetic migration benchmark; **no
eBird data, sensitive locations or real observer effort records were
downloaded**. Effort-aware prediction and effort-aware/adaptive arrival
estimation improve on opportunistic counts under equal travel effort, but
detection and occupancy are not identified separately in real data here; real
arrival estimates remain out of scope. See docs/review.md (`docs/review.md`).

## Implications and next tests

The study's scale path is: Expand from repeated visits at one site to regional passage and continental flyways. Give observation effort its own dynamics alongside seasonal occupancy. Next tests should preserve the committed gate, separate synthetic fixtures from empirical data, and evaluate acquisition, inference or policy alternatives under matched budgets.

## Conclusion

Migration and community science is a verified, reproducible local study. Its headline results, gate checks and limitations are recorded in the committed evidence and summarized in the results; empirical and deployment claims remain outside this pilot unless independently validated.
