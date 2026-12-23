import json
import tempfile
import unittest
from pathlib import Path

from migration_study import study
from migration_study.core import ARRIVALS, SURVEY_VISITS


class MigrationStudyTests(unittest.TestCase):
    def test_protocol_declares_synthetic_boundary_and_split(self):
        protocol = study.collect_protocol()
        self.assertEqual(protocol["pinned_simulation"]["arrival_days"], list(ARRIVALS))
        self.assertEqual(set(protocol["checklist_models"]), {"opportunistic_counts", "effort_aware_occupancy", "metrics"})
        self.assertEqual(protocol["arrival_surveys"]["equal_travel_effort"], "32 visits x 2.0 hours = 64 effort hours per policy")
        self.assertIn("eBird", " ".join(protocol["limitations"]))
        self.assertIn("No remote", protocol["release_boundary"])

    def test_generate_and_verify_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "evidence"
            study.generate_all(target)
            analysis = json.loads((target / "analysis.json").read_text())
            checklist_data = json.loads((target / "checklist-data.json").read_text())
            gate = analysis["gate_checks"]
            self.assertTrue(gate["pilot_gate_satisfied"])
            self.assertTrue(gate["all_sites_repeated"])
            self.assertTrue(gate["region_season_split_valid"])
            self.assertTrue(gate["effort_aware_beats_opportunistic"])
            self.assertTrue(gate["equal_travel_effort"])
            self.assertTrue(gate["migration_arrivals_pinned"])
            self.assertTrue(gate["no_detections_before_arrival"])
            self.assertTrue(gate["adaptive_beats_opportunistic_arrival"])
            self.assertTrue(gate["effort_aware_beats_opportunistic_arrival"])
            self.assertEqual(gate["checklists"], len(checklist_data["checklists"]))
            self.assertEqual(
                analysis["arrival_study"]["arrival_policies"]["adaptive_sampling"]["visits"],
                SURVEY_VISITS,
            )
            old = study.EVIDENCE_DIR
            try:
                study.EVIDENCE_DIR = target
                result = study.verify_existing()
                self.assertTrue(result["ok"])
                self.assertEqual(result["replayed_files"], 5)
            finally:
                study.EVIDENCE_DIR = old


if __name__ == "__main__":
    unittest.main()
