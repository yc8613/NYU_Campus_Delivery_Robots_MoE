import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

from moe_runtime.runtime import (
    CASES, ROOT, check_core, dry_run, inventory, read_json, run, validate_response, validate_run,
)


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.parent = Path(temporary.name)
        self.schema = read_json(ROOT / "core/output_schema.json")
        _, self.agents = inventory()
        self.calls = []

    def fixture(self, metadata):
        data = {
            key: [] if spec["type"] == "array" else "Offline fixture"
            for key, spec in self.schema["properties"].items()
        }
        data["agent"] = dict(metadata)
        data["evidence"] = [{
            "claim": "Test-only claim", "source_or_reference": "Fixture reference",
            "date_or_recency": "Synthetic", "evidence_type": "fixture", "notes": "Not genuine",
        }]
        return data

    def advice(self):
        row = {"finding": "Offline fixture", "specialists": [next(iter(self.agents))]}
        return {"recommended_next_step": "defer_field_operation", "rationale": "Offline fixture",
                "accessibility_risks": [row], "evidence_gaps": [], "operating_conditions": [row],
                "disagreements": []}

    def adapter(self, prompt):
        self.calls.append(prompt)
        if prompt.startswith("Given the exact case"):
            return json.dumps(self.advice()), "test-model"
        decoder = json.JSONDecoder()
        meta, _ = decoder.raw_decode(prompt.split("# AGENT METADATA\n", 1)[1])
        return json.dumps(self.fixture(meta)), "test-model"

    def test_frozen_core_and_all_prompt_bytes(self):
        self.assertEqual(check_core(), "FROZEN CORE INTACT")
        self.assertEqual(len(list(dry_run(self.parent).glob("*.txt"))), 21)

    def test_case_schema_and_isolated_contrasts(self):
        schema = read_json(ROOT / "core/input_schema.json")
        cases = [read_json(ROOT / "cases" / f"{case}.json") for case in CASES]
        for case in cases:
            Draft202012Validator(schema).validate(case)
        for contrast, key in zip(cases[1:], ("additional_context", "risk_consequence_context")):
            self.assertEqual({k for k in contrast if contrast[k] != cases[0][k]}, {key})

    def test_schema_identity_and_evidence(self):
        meta = next(iter(self.agents.values()))["metadata"]
        data = self.fixture(meta)
        self.assertEqual(validate_response(json.dumps(data), meta, self.schema), data)
        data["evidence"][0]["source_or_reference"] = ""
        with self.assertRaisesRegex(ValueError, "Evidence"):
            validate_response(json.dumps(data), meta, self.schema)
        data["agent"]["version"] = "wrong"
        with self.assertRaisesRegex(ValueError, "identity"):
            validate_response(json.dumps(data), meta, self.schema)
        data["evidence"] = {}
        with self.assertRaises(ValidationError):
            validate_response(json.dumps(data), meta, self.schema)

    def test_seven_agents_shared_context_and_separate_synthesis(self):
        directory = run(CASES[0], self.parent, self.adapter, mode="mock", model="test-model",
                        packet_id="fixture", cutoff="2026-12-11", evidence=b"Shared evidence fixture")
        manifest = validate_run(directory)
        self.assertEqual(len(self.calls), 8)
        self.assertEqual(set(manifest["specialists"]), set(self.agents))
        contexts = [p.split("# CASE CONTEXT\n")[1].split("# REQUIRED OUTPUT SCHEMA")[0] for p in self.calls[:7]]
        self.assertEqual(len(set(contexts)), 1)
        self.assertTrue(all(p.endswith("Shared evidence fixture") for p in self.calls[:7]))
        self.assertTrue(all(s["status"] == "valid" for s in manifest["specialists"].values()))
        self.assertIn("unverified", read_json(directory / "synthesis.json")["authorization"])
        with self.assertRaisesRegex(ValueError, "saved live"):
            validate_run(directory, replay=True)
        (directory / "case.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "digests"):
            validate_run(directory)

    def test_bad_json_preserved_retry_bounded_and_no_incomplete_synthesis(self):
        def fail_one(prompt):
            if '"name": "Team Promethean Technology Classification Agent"' in prompt:
                self.calls.append(prompt)
                return "invalid JSON", "test-model"
            return self.adapter(prompt)

        first = run(CASES[2], self.parent, fail_one, mode="mock", model="test-model")
        second = run(CASES[2], self.parent, fail_one, mode="mock", model="test-model")
        self.assertNotEqual(first, second)
        result = validate_run(first)
        missing = "team_promethean_classification_agent"
        self.assertEqual(len(self.calls), 16)
        self.assertEqual(len(result["specialists"][missing]["attempts"]), 2)
        self.assertEqual((first / missing / "raw-2.txt").read_text(), "invalid JSON")
        synthesis = read_json(first / "synthesis.json")
        self.assertEqual(synthesis["missing_or_invalid"], [missing])
        self.assertIsNone(synthesis["advice"])
        self.assertIn("hypothetical", synthesis["authorization"])
        self.assertIn("human", synthesis["human_gate"])
        self.assertFalse((first / "synthesis_request.txt").exists())

    def test_live_preflight_rejects_invalid_evidence_without_calling_provider(self):
        for packet, cutoff, evidence in (
            (" ", "2026-12-11", b"packet"), ("test", "20261211", b"packet"),
            ("test", "2026-02-30", b"packet"), ("test", "2026-12-11", b" "),
            ("test", "2026-12-11", b"\xff"),
        ):
            with self.subTest(cutoff=cutoff, evidence=evidence), self.assertRaises(ValueError):
                run(CASES[0], self.parent, self.adapter, mode="live", model="test-model",
                    packet_id=packet, cutoff=cutoff, evidence=evidence)
        self.assertEqual(self.calls, [])
        self.assertEqual(list(self.parent.iterdir()), [])

    def test_synthesis_keeps_disagreement_and_requires_attributed_evidence_gaps(self):
        from moe_runtime.synthesis import specialist_record, validate_advice

        first, second = list(self.agents)[:2]
        outputs = {name: self.fixture(entry["metadata"]) for name, entry in self.agents.items()}
        outputs[first]["recommendation_management_implication"] = "Defer field operation"
        outputs[second]["recommendation_management_implication"] = "Prepare a non-field experiment"
        outputs[first]["abstention_or_more_information_needed"] = ["Need measured clearance"]
        outputs[second]["evidence"] = []
        positions = specialist_record(outputs)
        self.assertNotEqual(positions[first]["recommendation"], positions[second]["recommendation"])
        advice = self.advice()
        with self.assertRaisesRegex(ValueError, "Evidence gaps"):
            validate_advice(advice, positions)
        advice["evidence_gaps"] = [{"finding": "Need clearance and sources", "specialists": [first, second]}]
        advice["disagreements"] = [{"finding": "Different preferred next steps", "specialists": [first]}]
        with self.assertRaisesRegex(ValueError, "at least two"):
            validate_advice(advice, positions)
        advice["disagreements"][0]["specialists"].append("unknown")
        with self.assertRaisesRegex(ValueError, "unknown specialist"):
            validate_advice(advice, positions)
        advice["disagreements"][0]["specialists"] = [first, second]
        validate_advice(advice, positions)

    def test_rejects_field_go_ahead_and_retains_invalid_synthesis(self):
        def offer_approval(prompt):
            if prompt.startswith("Given the exact case"):
                return json.dumps(dict(self.advice(), recommended_next_step="approve_field_operation")), "test-model"
            return self.adapter(prompt)

        directory = run(CASES[2], self.parent, offer_approval, mode="mock", model="test-model")
        synthesis = read_json(directory / "synthesis.json")
        self.assertEqual(validate_run(directory)["synthesis_status"], "failed")
        self.assertIsNone(synthesis["advice"])
        self.assertEqual(synthesis["human_decision"], "pending")
        self.assertIn("blocked", synthesis["field_operation"])
        self.assertIn("hypothetical", synthesis["authorization"])
        self.assertIn("approve_field_operation", (directory / "synthesis_raw.txt").read_text())

    def test_revalidated_artifacts_cannot_override_human_gate(self):
        from moe_runtime.runtime import digest, write_json

        directory = run(CASES[0], self.parent, self.adapter, mode="mock", model="test-model")
        path = directory / "synthesis.json"
        synthesis = read_json(path)
        synthesis["human_decision"] = "approved"
        write_json(path, synthesis)
        manifest_path = directory / "manifest.json"
        manifest = read_json(manifest_path)
        manifest["files"]["synthesis.json"] = digest(path.read_bytes())
        write_json(manifest_path, manifest)
        with self.assertRaisesRegex(ValueError, "authorization boundary"):
            validate_run(directory)

    def test_replay_rejects_mock_with_relabeled_manifest(self):
        from moe_runtime.runtime import write_json

        directory = run(CASES[0], self.parent, self.adapter, mode="mock", model="test-model")
        path = directory / "manifest.json"
        manifest = read_json(path)
        manifest["mode"] = "live"
        write_json(path, manifest)
        with self.assertRaisesRegex(ValueError, "case or mode"):
            validate_run(directory, replay=True)

    def test_cli_rejects_dry_run_combined_with_live_command(self):
        import subprocess
        import sys

        result = subprocess.run(
            [sys.executable, "-m", "moe_runtime", "--dry-run", "run", "--case", CASES[0],
             "--mode", "live"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("--dry-run cannot be combined", result.stderr)
