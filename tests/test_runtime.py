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

    def adapter(self, prompt):
        self.calls.append(prompt)
        if prompt.startswith("Given the exact case"):
            return "Mock synthesis only", "test-model"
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
