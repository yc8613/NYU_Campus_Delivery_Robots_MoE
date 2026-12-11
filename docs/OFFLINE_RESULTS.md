# Offline verification results

## Validation stage after ef59b2c

| Check | Observed result |
| --- | --- |
| `python tools/check_frozen_core.py` | FROZEN CORE INTACT |
| `python -m moe_runtime --dry-run` | 21 of 21 prompts reproduced and hash-verified, zero API calls |
| `python -m unittest discover -s tests -v` | 12 tests passed |
| Streamlit AppTest | Baseline and T03 rendered. Seven specialist panels displayed. Mock fixtures were excluded from both case comparison selectors and the single-run replay selector. |
| Python compilation and dependency checks | Runtime, dashboard and tests compiled. No broken requirements found. |
| Git diff against ef59b2c | No changes to the protected core, canonical agents, original cases or prompts, historical records, or original tools. |

No model API calls were made. Genuine T01/T02 comparison has not been exercised because verified saved live runs are not available. External evidence verification, Adoption candidate review and team approval remain pending.

## Previous implementation stage

At ef59b2c, frozen core verification, all 21 prompt checks, five unit tests, Python compilation and baseline/T03 Streamlit smoke checks passed.

## v0.4.3 classroom evidence integration

| Check | Observed result |
| --- | --- |
| Supplied archive verifier | 167 member hashes matched before and after; 21 specialist records and 3 syntheses verified |
| Archived case gate | All 3 cases reproduced the archived gate JSON byte for byte |
| Runtime replay verifier | Primary archive verified without creating an API runtime manifest |
| Offline test suite | 15 tests passed |
| Streamlit AppTest | Genuine T01, T02 and T03 displayed the archived synthesis and seven specialists per case; comparison, history and T03 notice were present |
| Regression checks | 21 original prompts reproduced, frozen core intact, Python compilation passed, and protected files match f1a3c9c |

No model API requests were made during verification or replay.

## Official Frozen v0.4.3 integration

The supplied official verifier ran in temporary extraction. All 85 checksums matched before and after, both deterministic gates reproduced byte for byte, and T01/T02 differed only in `additional_context`. The original official and historical archives passed replay verification. The offline suite passed all 17 tests, including the two official Streamlit scenarios and separate historical T03. The frozen core and all 21 original prompts passed regression checks. No model API calls were made.

## Group 2 submission preparation

The submission checkout passed all 17 offline tests, including Streamlit AppTest for both official scenarios, historical T03 and mock exclusion. The frozen core, official archive verifier and historical archive verifier passed. All model outputs in this submission are existing archived records.

The working system ZIP includes the canonical agents, runtime, dashboard, course tools, cases, prompts, test and release records, documentation, and the two original evidence archives. The package uses `requirements.txt` to install dependencies separately. Standalone run manifests leave Git commit and dirty-tree fields unset when checkout metadata is unavailable.
