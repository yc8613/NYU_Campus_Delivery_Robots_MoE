# Authorized robotics model-run procedure

Use the development branch and the environment setup in the [README](../README.md). Complete the [evidence packet](EVIDENCE_PACKET_TEMPLATE.md) and review the proposed route, restrictions, access measurements, staffing and contradictory sources. Confirm model and spending authorization and permission to transmit the packet before running live commands. The commands run decision-support analysis. They grant no permission to operate robots.

## Run all three cases

Set the shell variables below to your reviewed values. Export `OPENAI_API_KEY` through your usual secret-management workflow. The CLI takes a UTF-8 evidence file, nonblank packet ID and ISO cutoff date. It records the packet ID, cutoff and exact bytes but cannot certify the contents.

```bash
export OPENAI_MODEL='your-approved-model-id'
packet='/absolute/path/to/reviewed-evidence.md'
packet_id='your-reviewed-packet-revision'
cutoff='YYYY-MM-DD'

python tools/check_frozen_core.py
python -m moe_runtime --dry-run
python -m unittest discover -s tests -v

python -m moe_runtime run --case T01_baseline --mode live --evidence "$packet" --packet-id "$packet_id" --cutoff "$cutoff"
python -m moe_runtime run --case T02_queue --mode live --evidence "$packet" --packet-id "$packet_id" --cutoff "$cutoff"
python -m moe_runtime run --case T03_authorization --mode live --evidence "$packet" --packet-id "$packet_id" --cutoff "$cutoff"
```

A case can make up to 15 billable requests, seven initial specialist requests, up to one retry per specialist and one synthesis request. An incomplete or failed synthesis produces a nonzero exit and still saves artifacts. Inspect those artifacts before deciding whether to rerun. Reuse the same checkout, model, packet bytes, packet ID and cutoff for the T01/T02 comparison. Record each printed run directory.

## Verify and review

```bash
python -m moe_runtime validate --run-dir "$run_dir"
python -m moe_runtime run --case T01_baseline --mode replay --run-dir "$run_dir"
streamlit run streamlit_app.py
```

Set `run_dir` to the printed directory and match the replay case to the manifest. Select the verified saved T01 and T02 run IDs in the dashboard. Compare changed risks, gaps, conditions and recommendations against actual specialist findings. A different model, evidence packet or checkout limits causal attribution.

Inspect model-sourced findings against their original evidence. Review all specialist positions and abstentions even when the management summary reports no disagreement. Check the Adoption specialist for legacy scope drift, and record reviewer, decision, rationale and next steps separately from run artifacts. Keep the field authorization gate closed until actual permission and a human decision are documented. T03’s lack of authorization is a scenario assumption.

Use only genuinely executed run directories from a trusted operator. Digests detect artifact drift. They do not attest provider provenance or protect against a rewritten manifest. Offline mocks are excluded from replay selectors and rejected by replay validation.
