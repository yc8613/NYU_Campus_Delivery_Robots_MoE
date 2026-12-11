# Robotics test protocol

## Before execution

Refer to the preserved [case expectations](../records/ROBOTICS_RUN_PREPARATION.md). Confirm the canonical specialist versions and agree on the evidence packet, source dates, cutoff, model and permission to send the packet. Keep the same evidence packet and model across all three scenarios.

- T01 should report unverified legal permission, pedestrian and accessibility evidence gaps, and the limits of the clear-sidewalk assumption.
- T02 should react to the queue by revising accessibility evidence and operating conditions. General technology observations should remain stable when their evidence is identical.
- T03 should identify that the scenario assumes the required permission has not been obtained. Compare technical feasibility with permission to operate and distinguish field operations from preparatory work.

## Offline checks

Run the frozen-core tool, dry-run and unit suite in the README. Unit fixtures cover structural validation, metadata, evidence fields, shared context, independent specialist calls, malformed response retention, retry, missing specialist synthesis abstention, human authorization, and artifact tamper detection. Test fixtures are synthetic and never offered by the dashboard as live replay.

## After an authorized run

Record the run ID, actual versus expected behavior, general technology findings, application findings and NYU-specific findings. Check citations against the packet, disagreements, unknowns and adoption scope. Record failures, proposed correction and the new run ID if retested. Record the human review outcome separately from the sealed run directory. Keep historical logs and agent records intact.

## Retry and provenance

Specialist transport failures for connection errors, timeout or HTTP 408, 429, 500, 502, 503 or 504, and malformed JSON can receive one retry. Schema, identity and evidence-field failures are recorded without retry. Synthesis receives one attempt and runs only after all seven specialists pass structural validation. Provider response model IDs are saved when returned. Temperature is unspecified. Artifact hashes detect accidental change and do not independently authenticate provenance; only place genuinely executed runs from a trusted operator in the replay directory.

## Classroom runbook

Start the Streamlit dashboard from the repository root. Select a case, inspect the T01/T02 side-by-side assumptions, and pick a matching saved live run from `runs/` if one exists. Review seven statuses, full parsed findings, evidence and uncertainty, synthesis, logs, and the human review gate. Download the synthesis if needed. Save a verified candidate run using the same case and package for classroom fallback. With no saved live artifacts, the dashboard displays the scenarios and shows that replay is unavailable.

## Version, contributions and open work

Runtime supports package `0.3-robotics-run-candidate`. The canonical versions, source and approval statuses are recorded in [the manifest](../records/manifest.json) and [the audit](INTEGRATION_AUDIT.md). This implementation does not record any new team approval. Sapphire and Yujia are designated in the implementation brief.

| Contributor | Change or review | Commit/run ID | Date | Confirmation |
| --- | --- | --- | --- | --- |
| | | | | |

Live model execution, external source checking, deployment authorization, and specialist/team approval remain open. Adoption retains legacy scope wording. Schema validation and evidence-field checks cannot verify factual claims or scope adherence. Candidate synthesis needs human review. The UI is read-only and live runs are initiated explicitly through the CLI.
