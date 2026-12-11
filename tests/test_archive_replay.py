import tempfile
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from moe_runtime.archive_replay import load_archive
from moe_runtime.runtime import CASES, ROOT


class ArchiveReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = load_archive()

    def test_archive_lineage_and_independent_gates(self):
        for case, permission, pickup in zip(
            CASES, ("unverified", "unverified", "missing_in_scenario"),
            ("clear_in_scenario", "queue_narrows_passage_in_scenario", "clear_in_scenario"),
        ):
            item = self.archive["cases"][case]
            labels = [entry["lineage"] for entry in item["specialists"].values()]
            self.assertEqual(labels.count("v0.4 carry-forward"), 5)
            self.assertEqual(labels.count("v0.4.3 rerun"), 2)
            gate = item["decision_gate"]
            self.assertEqual(gate["disposition"], "DEFER_LIVE_PUBLIC_ROUTE")
            self.assertEqual(gate["authorization"]["status"], permission)
            self.assertEqual(gate["pickup"]["status"], pickup)
            self.assertTrue(gate["human_review_required"])
        self.assertIn("pause dispatch", self.archive["cases"][CASES[1]]["decision_gate"]["pickup"]["pause_when"])
        self.assertIn("off-route", self.archive["cases"][CASES[2]]["decision_gate"]["authorization"]["internal_work"])

    def test_changed_archive_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "evidence.zip"
            evidence = ROOT / "evidence" / self.archive["release"]["primary_classroom_evidence"]
            path.write_bytes(evidence.read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                load_archive(path)

    def test_dashboard_renders_all_three_archived_cases_and_comparison(self):
        app = AppTest.from_file(str(ROOT / "streamlit_app.py")).run()
        self.assertEqual(app.radio[0].value, "Verified local Qwen archive")
        for case in CASES:
            app.selectbox[0].set_value(case).run()
            self.assertFalse(app.exception)
            labels = [panel.label for panel in app.expander]
            self.assertEqual(sum("v0.4 carry-forward" in label for label in labels), 5)
            self.assertEqual(sum("v0.4.3 rerun" in label for label in labels), 2)
            self.assertTrue(any("Raw management synthesis" == title.value for title in app.subheader))
            expected = self.archive["cases"][case]["synthesis"].strip()
            self.assertTrue(any(block.value.strip() == expected for block in app.markdown))
            self.assertEqual(len(app.table), 1)
            self.assertIn("Dispatch pause", str(app.table[0].value))
            self.assertTrue(any("v0.4.2" == block.value.strip("*") for block in app.markdown))
            if case == "T03_authorization":
                self.assertTrue(any("Technical feasibility" in alert.value for alert in app.warning))
