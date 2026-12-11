# NYU Campus Delivery Robots — Seven-Expert MoE Decision Support System

Group 2 evaluated whether NYU should pilot autonomous ground delivery of pre-ordered weekday lunches from Upstein to an outdoor pickup point at Brittany Hall in Spring 2027. The proposed route and pickup conditions are case assumptions.

## Official execution status

| Item | Official frozen run |
| --- | --- |
| Execution snapshot | Sapphire v0.4.3 |
| Execution date | December 11, 2026 (New York) |
| Model | Qwen2.5-7B-Instruct-Q4_K_M |
| Runtime | Local llama.cpp |
| Cases | T01 clear-pickup baseline and T02 queue contrast |
| Specialist executions | 14 fresh calls, seven per case, with zero reused retest outputs |
| Specialist validation | All 14 passed the course structural and exact metadata checks |
| Management records | Two model syntheses and two independently computed decision gates |

Both independent gates defer public-route operation pending verification and human review. The official T02 synthesis adds the explicit dispatch pause if accessible passage cannot be maintained. The archived Landscape specialist still recommends a pilot, making the disagreement visible for review. The team confirmed this snapshot for the formal case and classroom demo. See the [team freeze confirmation record](records/TEAM_FREEZE_CONFIRMATION.md).

## Classroom replay

Use Python 3.11 or newer. From the extracted package root or a repository checkout, install the pinned dependencies once.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

With dependencies installed, verification and replay work offline without a model server or API key.

```bash
python tools/check_frozen_core.py
python -m moe_runtime.official_replay
python -m moe_runtime.archive_replay
python -m unittest discover -s tests -v
python -m streamlit run streamlit_app.py
```

The dashboard defaults to **Official Frozen v0.4.3 Run**. Select T01 and T02 to view the original outputs, independent gates, and side-by-side comparison. Switch to **Historical v0.4–v0.4.3 Retest Evidence** for T03 and the failure, correction and retest timeline. **Saved OpenAI Runtime Runs** is a separate development replay mode. [Classroom runbook](docs/CLASSROOM_REPLAY_RUNBOOK.md)

## Submission evidence and system files

| Item | Location and role |
| --- | --- |
| Official frozen execution archive | [Official T01/T02 ZIP](evidence/Group2_v0.4.3_Frozen_T01_T02_Official_Run.zip), with `RUN_RECORD.json`, freeze designation, exact requests, raw responses, syntheses, case gates and source package |
| Historical testing archive | [Historical T01/T02/T03 ZIP](evidence/Group2_v0.4.3_T03_T02_T01_Retest_Evidence.zip), with 21 specialist records from 15 v0.4 carry-forwards and six v0.4.3 reruns, three syntheses and three gates |
| Versions and archive digests | [Evidence release manifest](evidence/RELEASE_MANIFEST.json), repository [development agent manifest](records/manifest.json), and `validation/specialist_versions.json` in the official archive |
| Frozen core | [Common instructions and input/output schemas](core/) and [core SHA-256 manifest](FROZEN_CORE_SHA256.txt) |
| Orchestration, rules and UI | [Python runtime and replay loaders](moe_runtime/), `tools/robotics_case_gate.py` inside the archived inference source package, and [Streamlit dashboard](streamlit_app.py) |
| Testing and corrections | [Case log](records/test_log.csv), [official validation](docs/OFFICIAL_RUN_VALIDATION.md), [historical validation](docs/ARCHIVE_VALIDATION.md) and [offline test results](docs/OFFLINE_RESULTS.md). The historical archive also includes `validation/RETEST_REVIEW.md`. |

See the [Final MoE Integration Record](records/FINAL_MOE_INTEGRATION_RECORD.md) and [Team Contribution Record](records/TEAM_CONTRIBUTION_RECORD.md) for the final workflow, testing history and member contributions.

### Seven specialist versions

| Specialist | Original v0.3 package | Official v0.4.3 run |
| --- | --- | --- |
| Promethean Classification | `0.2-team-approved` | Same |
| Emerging Technology Evolution | `0.2-provisional-five-candidates-untested` | Same |
| Organizational Adoption | `0.3-robotics-candidate` | `0.4.3-robotics-retest-candidate` |
| Diffusion | `0.3-robotics-candidate` | Same |
| Adoption | `1.1-team-approved` | `0.4.3-robotics-retest-candidate` |
| Emerging Technology Landscape | `Group2-v0.1-team-approved` | Same |
| Disruption | `0.1-team-provisional` | Same |

The official archive preserves the exact inference source, including the two revised specialist versions. Version labels reflect their original metadata. The team's confirmation record governs approval of the submission snapshot.

## Known limitations and human review

NYU operating authorization, route measurements, staffing, demand and costs are unverified. Labor savings and shorter wait times are hypotheses. Some market maturity and feasibility claims in the model text exceed the supplied evidence. The rule-based gates and structural tests help reviewers assess the proposal. An accountable human must verify permission and readiness before reconsidering real field operation.

## Historical development workflow

The original v0.3 package in `agents/`, `core/`, `cases/`, `prompts/` and `tools/` preserves the manual seven-expert course workflow. Its earlier version notes and readiness instructions describe that development period. The official v0.4.3 results are complete and use the source snapshot inside the official evidence archive.

For that earlier workflow, [run preparation](records/ROBOTICS_RUN_PREPARATION.md) records the original case expectations. `tools/build_prompt.py` rebuilds packets and `tools/validate_response.py` checks their JSON responses. `python -m moe_runtime --dry-run` verifies the 21 original packets without any model request. The [development CLI runbook](docs/LIVE_EXECUTION_RUNBOOK.md) and [evidence packet template](docs/EVIDENCE_PACKET_TEMPLATE.md) remain available for separately authorized development runs.
