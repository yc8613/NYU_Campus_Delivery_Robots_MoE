import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from moe_runtime.runtime import CASES, ROOT, write_json


class DashboardTests(unittest.TestCase):
    def test_mock_runs_never_appear_in_either_replay_selector(self):
        with tempfile.TemporaryDirectory() as temp:
            runs = Path(temp) / "runs"
            for case in CASES:
                fixture = runs / f"mock-{case}"
                fixture.mkdir(parents=True)
                write_json(fixture / "manifest.json", {"mode": "mock", "case": case})
            original_glob = Path.glob

            def glob(path, pattern):
                return original_glob(runs if path == Path("runs") else path, pattern)

            with patch.object(Path, "glob", glob):
                app = AppTest.from_file(str(ROOT / "streamlit_app.py")).run()
                app.radio[0].set_value("Saved OpenAI Runtime Runs").run()
                self.assertFalse(app.exception)
                self.assertEqual(len([x for x in app.expander if "No replay selected" in x.label]), 7)
                selectors = [s for s in app.selectbox if s.label != "Scenario"]
                self.assertEqual(len(selectors), 3)
                self.assertTrue(all(s.options == ["Select a run"] for s in selectors))
                app.selectbox[0].set_value(CASES[2]).run()
                self.assertFalse(app.exception)
                self.assertEqual(app.selectbox[-1].options, ["Select a run"])
