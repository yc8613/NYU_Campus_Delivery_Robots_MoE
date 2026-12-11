# Codex implementation brief — NYU Robotics MoE v0.3

Status: **development proposal, NOT a frozen release**. Owners: Sapphire (integration, output analysis, demo explanation) and Yujia (runtime, packaging, demo operation). Source of truth is this repository's existing files, especially `README.md`, `records/manifest.json`, `records/ROBOTICS_RUN_PREPARATION.md`, `records/VERSION_CHANGE_LOG.md`, and `records/scope_review.md`.

## Objective
Implement a reproducible, application-level seven-specialist MoE **without replacing or silently rewriting the seven existing agents**. The management case is NYU Washington Square, pre-ordered weekday-lunch meals, Upstein (5 University Place) to a proposed outdoor pickup point at Brittany Hall (55 East 10th Street), Spring 2027. Route and pickup are proposed assumptions; actual route dimensions, crossings, staffing, accessibility and legal permission are unverified. Do not claim NYU has approved any pilot.

## Repository audit FIRST
1. Inspect the complete repo including duplicate top-level agent directories vs `agents/`. The canonical seven entries should come from `records/manifest.json`. Do not accidentally execute the wrong copy; document any duplicate drift using SHA-256.
2. Run `python tools/check_frozen_core.py`. Preserve the hash-protected files and `FROZEN_CORE_SHA256.txt` byte-for-byte. Do not alter historical runs/responses.
3. Compare repository files against `records/PACKAGE_VERIFICATION.json`. Verify all 21 prebuilt packets match their current agent instructions and cases. Identify drift rather than overwriting silently.
4. Flag that `team_adoption_agent` includes legacy customer-service scope. Flag provisional/approval-pending versions. Diffusion and Organizational Adoption are v0.3 robotics *candidates*, not team-approved release versions.
5. Report results in `docs/INTEGRATION_AUDIT.md`.

## Implement in an additive runtime package
- Use Python 3.11+ and minimal pinned dependencies. A small, testable OpenAI API adapter is acceptable, but do not require model calls for unit tests.
- Add a CLI: `python -m moe_runtime run --case T01_baseline --mode live`, `python -m moe_runtime run --case T01_baseline --mode replay --run-dir <verified-run-directory>`, and `python -m moe_runtime validate --run-dir <run-directory>` (may adjust exact syntax, document changes).
- Compose prompts from *exact* repository `core/common_instructions.md`, `agents/<id>/specialist_instructions.md`, `agents/<id>/agent_metadata.json`, case JSON, and core output schema. Reuse `tools/build_prompt.py` or a byte-equivalent implementation. Each specialist independently receives the **same** case data.
- Run seven specialists through configurable API model; parse/validate exact core output JSON Schema (not just JSON parse), verify `agent.name/specialty/version` against metadata, keep raw response before validation, preserve failures, abstentions, confidence and missing evidence. Retry only transient transport or format errors with an explicitly documented limit; never fabricate compliant content.
- Store every run in an isolated UTC-stamped folder with exact case JSON, prompt SHA256/file, raw response, parsed response when valid, per-agent status/errors, model/version/temperature if known, timestamps, evidence cutoff/source packet ID, code commit SHA, core hash check, and immutable manifest. Never overwrite previous runs.
- Add synthesis as a **separate** bounded step using `records/synthesis_prompt.txt` and all seven valid, traceable outputs. If any specialist is missing or invalid, show incomplete status and either abstain from final management advice or clearly label it as partial, without pretending seven experts agreed.
- Preserve disagreements and unknown permissions. Unknown legal permission ≠ approval. In T03 the **scenario assumption** is authorization not obtained, not an externally confirmed NYU fact. No automated deployment approval.
- Implement `--dry-run` to inspect 21 composed prompts with zero API calls, plus unit tests with deterministic fake responses. Clearly separate mocks/replays/live executions.

## Cases and testing
- T01_baseline: sidewalk assumed clear, no queue, permission unverified.
- T02_queue: change only queue / available sidewalk near pickup; retain all other inputs.
- T03_authorization: change the legal authorization assumption relative to baseline; report it as hypothetical.
- Before running, preserve `records/ROBOTICS_RUN_PREPARATION.md` expectations; log actual-vs-expected, weaknesses, correction/retest, three-level findings general technology → application → NYU-specific. The baseline and T02 may have the same final management decision if reasons and operating conditions adjust.
- Add unit tests for SHA integrity, case isolated-difference checks, 7-agent routing, schema validation, metadata matching, malformed response, missing agent, evidence traceability, synthesis abstention, and authorization boundary.
- Do not mark live tests 'passed' without genuine model invocations and inspected outputs.

## Classroom demo
Build a minimal Streamlit UI or equivalent (if dependencies allow) showing case selector, frozen/candidate version, seven agent statuses, expandable complete outputs, references and uncertainty, synthesis, baseline/T02 comparison, human-review gate, logs and errors, and explicitly labeled replay of real previous saved outputs. No invented sample output displayed as real. A fallback saved-run demo should use the same input and the same frozen version as the live setup.

## Release deliverables
README run/replay/test instructions; `.env.example` (NO secrets); `.gitignore` for credentials/runtime outputs; pinned requirements; `docs/INTEGRATION_AUDIT.md`; `docs/TEST_PROTOCOL.md`; version & contribution records; demo runbook; truthful known limitations; tests runnable offline. Keep any proposed agent-scope fixes in separate versioned candidate files, NOT edits to the original core or approved specialist instructions, until team approval.

## Implementation sequence
(1) repo audit, (2) additive runtime + offline tests, (3) demo UI + replay, (4) authorized live runs/evidence validation, (5) team approval and freeze. Produce real test artifacts, not claims of execution.

## Acceptance criteria
- Hash-protected frozen core unchanged.
- Seven canonical agents discovered and exact metadata/version retained.
- Deterministic dry-run and offline tests pass.
- Three scenarios and 21 prompt packets accounted for.
- Actual live-run status reported truthfully, including API/permission blockers.
- Synthesis never hides invalid/missing experts or unknown legal authorization.
- Streamlit UI demonstrable in replay mode only when genuine saved results exist.
- Final team release remains *unfrozen* until approvals and live tests are complete.
