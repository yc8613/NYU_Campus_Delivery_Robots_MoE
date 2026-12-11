# Sapphire MoE｜NYU campus meal-delivery run candidate

Package version: 0.3-robotics-run-candidate. Upstein to Brittany Hall. This is the manual seven-expert course workflow. Team confirmation and model execution are pending. Historical responses are retained as earlier evidence.

1. Review records/ROBOTICS_RUN_PREPARATION.md, the version record and the scope caution. Confirm specialist versions and a common verified evidence packet and cutoff.
2. Run python3 tools/check_frozen_core.py from the extracted folder. The 21 case-specific prompt packets are in prompts/. Rebuild affected packets with tools/build_prompt.py after changing an input or approved specialist version.
3. Execute each packet independently using the course workflow. Save the unedited JSON in outputs/ and record case, specialist version, model, run date and evidence packet.
4. Check each response with python3 tools/validate_response.py <response.json>. Review application scope, sources, authority and general-evidence invariance manually. Check the Adoption response closely for legacy customer-service scope.
5. For each case, use the exact inputs, all seven valid responses and records/synthesis_prompt.txt to produce a management synthesis. Log the results, failures, corrections and retests in records/test_log.csv.
6. Freeze once team confirmation and tests are complete. Rerun T01 and T02 for the official case and demo.

## Python runtime and classroom demo

Python 3.11+ required. Install the pinned runtime and dashboard dependencies in a virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tools/check_frozen_core.py
python -m moe_runtime --dry-run
python -m unittest discover -s tests -v
streamlit run streamlit_app.py
```

Dry-run verifies the 21 original packets and writes copies to a new directory under `runs/`. It makes zero model requests. The dashboard can inspect the scenarios and canonical specialist versions before live evidence exists.

For an authorized candidate run, export `OPENAI_API_KEY` and `OPENAI_MODEL` in the shell. The example environment file lists variable names. Supply the reviewed UTF-8 evidence packet, its ID and cutoff for each scenario.

```bash
python -m moe_runtime run --case T01_baseline --mode live --evidence /path/to/evidence.txt --packet-id reviewed-packet --cutoff YYYY-MM-DD
python -m moe_runtime validate --run-dir runs/<run-id>
python -m moe_runtime run --case T01_baseline --mode replay --run-dir runs/<run-id>
```

Replace the placeholders before running. T02 and T03 are available as `T02_queue` and `T03_authorization`. Use the same evidence packet and cutoff for the scenario series. The offline test protocol, replay workflow and approval status are recorded in [docs](docs/TEST_PROTOCOL.md).

For the three-case series, see the [authorized execution runbook](docs/LIVE_EXECUTION_RUNBOOK.md) and [evidence packet template](docs/EVIDENCE_PACKET_TEMPLATE.md). The dashboard can compare saved T01 and T02 outputs. Structured management recommendations and the application-owned authorization boundary are documented in the [validation review](docs/SYNTHESIS_VALIDATION_REVIEW.md).

## Primary classroom demo · Official Frozen v0.4.3 Run

Run `python -m moe_runtime.official_replay`, then `streamlit run streamlit_app.py`. The default dashboard opens the user-designated frozen T01/T02 run from December 11, 2026: 14 fresh local Qwen specialist calls, two syntheses and two independent decision gates. No model service or API key is needed for replay.

The historical archive retains the v0.4–v0.4.3 test history and T03 regulatory stress case. The OpenAI runtime replay is also available as its own mode. See the [classroom runbook](docs/CLASSROOM_REPLAY_RUNBOOK.md), [official validation](docs/OFFICIAL_RUN_VALIDATION.md) and [release manifest](evidence/RELEASE_MANIFEST.json).
