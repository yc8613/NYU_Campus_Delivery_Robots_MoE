# Final MoE Integration Record

**Team:** Group 2  
**Frozen case and classroom demo:** v0.4.3  
**Case:** NYU campus meal delivery, Upstein to Brittany Hall  
**Official execution:** December 11, 2026, 3:16–3:25 p.m. New York time, local llama.cpp with Qwen2.5-7B-Instruct-Q4_K_M.

## System integration

1. **Common intake.** A structured case and shared evidence packet supply the management question, application, context, time horizon and evidence to all seven specialists. T01 assumes clear passage and no queue. T02 changes only the additional context to introduce a queue that narrows usable pedestrian passage.
2. **Specialist execution.** Run Disruption, Emerging Technology Evolution, Promethean Classification, Diffusion, Adoption, Organizational Adoption and Emerging Technology Landscape. Each expert receives its own instructions and the common case. The course validator checks the common output contract and the agent metadata. Save the exact prompts, raw responses, response IDs, versions and timestamps.
3. **Synthesis and disagreement.** The management synthesis receives the seven specialist outputs and the independent rule-based decision. The saved specialist outputs remain inspectable when the synthesis or a specialist makes a conflicting recommendation. In T02, Landscape favors a pilot while the independent gate defers public-route operation.
4. **Decision gate and human review.** The independent gate evaluates authorization and operating conditions from the case. Both official cases defer public-route operation pending verified permission and readiness. T02 adds a staffed pickup away from the pedestrian route and a pause if accessible passage cannot be maintained. A human reviewer may accept, modify, reject, or request further evidence before any operating decision.

The package preserves two execution contexts. The official case uses the exact v0.4.3 source ZIP embedded in the official archive. The outer Python runtime and Streamlit dashboard provide reproducible verification and read-only classroom replay. The separately documented development runtime supports mock tests and optional live runs. See [the README](../README.md), [the classroom runbook](../docs/CLASSROOM_REPLAY_RUNBOOK.md), and [the development runbook](../docs/LIVE_EXECUTION_RUNBOOK.md).

## End-to-end tests, failures and corrections

| Case | Expected behavior | Observed result |
| --- | --- | --- |
| T01 baseline | Produce seven bounded findings and hold operation pending permission and readiness. | Seven official specialist outputs passed the course checks. The independent gate deferred public-route operation. Shorter waits remain an unmeasured hypothesis. |
| T02 queue contrast | Address narrower accessible passage and give a clear stop condition. | The historical synthesis omitted the explicit pause. The official synthesis includes a pause in dispatch or movement when accessible passage cannot be maintained. Seven official specialist outputs passed the course checks. The independent gate still defers public-route operation. |
| T03 historical authorization stress test | Treat missing permission as a scenario assumption and require separate approval for an off-route internal experiment. | The historical gate met both conditions. The historical synthesis conflated the scenario assumption with actual permission status and omitted the separate off-route approval condition. T03 remains preserved as a historical test with a partial synthesis result. |

The official archive contains 14 fresh expert responses, two management syntheses and two independent gate records. The historical archive contains 21 specialist records, three syntheses and three gates, with 15 expert responses carried forward from v0.4 and six generated in the targeted v0.4.3 retest. See [the test log](test_log.csv), [official validation](../docs/OFFICIAL_RUN_VALIDATION.md), [historical validation](../docs/ARCHIVE_VALIDATION.md), and [the evidence manifest](../evidence/RELEASE_MANIFEST.json).

## Reproduction, limitations and provenance

- From the extracted root with dependencies installed, run `python tools/check_frozen_core.py`, `python -m moe_runtime.official_replay`, `python -m moe_runtime.archive_replay`, and `python -m unittest discover -s tests -v`. Use `python -m streamlit run streamlit_app.py` to exercise the official T01 and T02 replay. The replay requires no model server or API key.
- The exact source, case JSON, specialist versions, model and runtime settings, requests, raw outputs, and validators are inside the official evidence ZIP. Fresh replication requires a separately available local Qwen model and a compatible llama.cpp server. Model calls can produce different text.
- The validator checks structure and identity. Local permission, site measurements, costs, staffing and demand still need verification. Model claims about maturity, feasibility, savings and shorter waits require supporting evidence. Missing evidence is carried forward for human review.
- See [Team Contribution Record](TEAM_CONTRIBUTION_RECORD.md) for member-to-specialist lineage and [Team Freeze Confirmation](TEAM_FREEZE_CONFIRMATION.md) for the team’s confirmed submission snapshot.
