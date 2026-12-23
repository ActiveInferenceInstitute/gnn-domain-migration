import math
import unittest

from migration_study.core import (
    ARRIVALS,
    DAYS,
    DEV_DAYS,
    DEV_REGIONS,
    REGIONS,
    SURVEY_VISITS,
    TRAVEL_EFFORT_HOURS,
    adaptive_survey,
    detection_probability,
    estimate_first_detection,
    evaluate_checklist_models,
    fit_effort_arrival_model,
    make_checklists,
    opportunistic_schedule,
    repeat_visit_summary,
    run_arrival_study,
    split_summary,
)


class MigrationCoreTests(unittest.TestCase):
    def test_checklist_pinned_and_split(self):
        first = make_checklists()
        second = make_checklists()
        self.assertEqual(first, second)
        rows = first["checklists"]
        self.assertTrue(len(rows) > 50)
        self.assertEqual(len({row["checklist_id"] for row in rows}), len(rows))
        self.assertEqual(first["arrival_days"], list(ARRIVALS))
        split = split_summary(rows)
        self.assertFalse(split["split_leakage"])
        self.assertGreater(split["development_rows"], 0)
        self.assertGreater(split["held_out_rows"], 0)
        self.assertTrue(any(region >= DEV_REGIONS for region in split["held_out_regions"]))
        self.assertGreater(split["held_out_days"][1], DEV_DAYS)
        for row in rows:
            self.assertIn(row["detected"], (0, 1))
            self.assertTrue(1.0 <= row["effort"] <= 4.0)
            self.assertTrue(1 <= row["day"] <= DAYS)
            if row["day"] < ARRIVALS[row["region"]]:
                self.assertEqual(row["detected"], 0)

    def test_repeated_visit_units(self):
        rows = make_checklists()["checklists"]
        summary = repeat_visit_summary(rows)
        self.assertEqual(summary["distinct_sites"], REGIONS * 2)
        self.assertTrue(summary["all_sites_repeated"])
        self.assertEqual(summary["repeated_visit_sites"], summary["distinct_sites"])
        self.assertGreaterEqual(summary["min_visits_per_site"], 2)

    def test_detection_probability_bounds(self):
        self.assertEqual(detection_probability(0.0), 0.0)
        low = detection_probability(1.0)
        high = detection_probability(4.0)
        self.assertGreater(high, low)
        self.assertLess(high, 1.0)
        self.assertTrue(math.isclose(low, 1.0 - math.exp(-0.45), rel_tol=0.0, abs_tol=1e-12))

    def test_effort_aware_baseline_beats_opportunistic(self):
        rows = make_checklists()["checklists"]
        result = evaluate_checklist_models(rows)
        self.assertLess(
            result["effort_aware_occupancy"]["log_loss"],
            result["opportunistic_counts"]["log_loss"],
        )
        self.assertLess(
            result["effort_aware_occupancy"]["brier"],
            result["opportunistic_counts"]["brier"],
        )
        self.assertEqual(len(result["effort_aware_occupancy"]["weights_intercept_log_effort_day"]), 3)
        self.assertEqual(result, evaluate_checklist_models(rows))

    def test_arrival_surveys_equal_effort_and_errors(self):
        opportunistic = opportunistic_schedule()
        self.assertEqual(len(opportunistic), SURVEY_VISITS)
        adaptive = adaptive_survey()
        self.assertEqual(len(adaptive), SURVEY_VISITS)
        self.assertTrue(all(visit["effort"] == TRAVEL_EFFORT_HOURS for visit in adaptive))
        result = run_arrival_study()
        policies = result["arrival_policies"]
        self.assertEqual(len({p["total_effort_hours"] for p in policies.values()}), 1)
        self.assertLess(policies["effort_aware_occupancy"]["mae_days"], policies["opportunistic_counts"]["mae_days"])
        self.assertLess(policies["adaptive_sampling"]["mae_days"], policies["opportunistic_counts"]["mae_days"])
        self.assertTrue(0.2 <= policies["effort_aware_occupancy"]["fitted_beta"] <= 0.8)
        self.assertEqual(result, run_arrival_study())

    def test_first_detection_and_threshold_model_known_cases(self):
        visits = [
            {"day": 3, "region": 0, "effort": 2.0, "detected": 0},
            {"day": 5, "region": 0, "effort": 2.0, "detected": 1},
            {"day": 2, "region": 1, "effort": 2.0, "detected": 1},
        ]
        estimates = estimate_first_detection(visits)
        self.assertEqual(estimates[:2], [5, 2])
        self.assertEqual(estimates[2], DAYS + 1)
        fit = fit_effort_arrival_model(visits)
        self.assertIn(fit["fitted_beta"], [0.2 + 0.05 * index for index in range(13)])
        self.assertEqual(len(fit["arrival_estimates"]), REGIONS)
        self.assertEqual(fit, fit_effort_arrival_model(visits))


if __name__ == "__main__":
    unittest.main()
