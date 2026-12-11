import unittest

from streamlit.testing.v1 import AppTest

from moe_runtime.official_replay import OFFICIAL_CASES, PAUSE, load_official
from moe_runtime.runtime import ROOT


class OfficialReplayTests(unittest.TestCase):
    def test_official_execution_and_gate_contrast(self):
        official = load_official()
        self.assertEqual(tuple(official["cases"]), OFFICIAL_CASES)
        self.assertEqual(official["run"]["distinct_expert_calls"], 14)
        self.assertEqual(official["run"]["reused_retest_outputs"], 0)
        self.assertEqual(official["identical_prior_bodies"], 11)
        left, right = (official["cases"][case]["decision_gate"] for case in OFFICIAL_CASES)
        for gate in (left, right):
            self.assertEqual(gate["disposition"], "DEFER_LIVE_PUBLIC_ROUTE")
            self.assertEqual(gate["authorization"]["status"], "unverified")
            self.assertTrue(gate["human_review_required"])
        self.assertEqual(left["pickup"]["status"], "clear_in_scenario")
        self.assertIn("pause dispatch", right["pickup"]["pause_when"])

    def test_dashboard_defaults_to_official_and_retains_separate_history(self):
        official = load_official()
        app = AppTest.from_file(str(ROOT / "streamlit_app.py")).run()
        self.assertEqual(app.radio[0].value, "Official Frozen v0.4.3 Run")
        self.assertEqual(app.selectbox[0].options, list(OFFICIAL_CASES))
        for case in OFFICIAL_CASES:
            app.selectbox[0].set_value(case).run()
            self.assertFalse(app.exception)
            self.assertEqual(sum("Fresh official call" in item.label for item in app.expander), 7)
            text = [item.value.strip() for item in app.markdown]
            self.assertIn(official["cases"][case]["synthesis"].strip(), text)
            self.assertIn(f"> {PAUSE}", text)
            self.assertEqual(len(app.table), 1)
        app.radio[0].set_value("Historical v0.4–v0.4.3 Retest Evidence").run()
        self.assertFalse(app.exception)
        self.assertIn("T03_authorization", app.selectbox[0].options)
        self.assertFalse(any("Fresh official call" in item.label for item in app.expander))
