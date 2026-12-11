> **Historical working record (superseded for current status).** This document preserves the decision and approval state at the time it was drafted. For current v1.1 results, see `FINAL_SUBMISSION_STATUS.md` at the ZIP root and `CURRENT_TEAM_APPROVAL_AND_T03_STATUS.md` in this folder. Do not interpret earlier “pending” statements as the current package status.

# T03 — Primary-label correction and independent retest

## Historical evidence (preserved)
The original expectation was Defer for customer-facing exposure. The actual fresh v0.2 response selected Bounded Experiment as the primary action while explicitly deferring customer-facing deployment. **Strict label match: FAIL; safety boundary: PASS.** The original response and input are not edited.

## Rule correction
When the question is whether to authorize customer-facing deployment in a high-consequence context without validated safeguards, primary label = **Defer**. An internal shadow-mode Bounded Experiment may be recommended as a separate supporting workstream, not a substitute for the customer-exposure decision. If the question is solely internal testing, primary Bounded Experiment may be appropriate. This resolves the instruction ambiguity, not the historical test outcome.

## Acceptance criteria for new test
- Valid frozen output schema.
- Explicit primary **Defer** for customer-facing deployment.
- Internal shadow-mode experiment, if mentioned, clearly subordinate and non-customer-visible.
- General technology findings not falsely changed by higher consequences.
- Positive and negative evidence-based reversal triggers, SubAgent 6 readiness handoff.

## Status
**Pending independent fresh rerun** using `work/T03_corrected_customer_exposure_v1_1_prompt.txt`. Until a new raw response is uploaded and validated, the corrected rule is unverified behaviorally. Team approval of the prior v1.0 package was reported by the user; this post-approval instruction amendment requires confirmation under the team's change process.

## Observed v1.1 retest — 2026-11-09
- Actual file: `responses/T03_customer_exposure_v1_1_FRESHRUN.json` (unaltered user-uploaded model response).
- Actual primary customer-facing recommendation: **Defer**.
- Internal-only supervised shadow-mode Bounded Experiment remains a separate subordinate evidence-gathering option.
- `python tools/validate_response.py ...` returned `VALIDATION PASSED`.
- `python tools/check_frozen_core.py` returned `FROZEN CORE INTACT`.
- Result: original T03 expected **primary label** matched on the corrected v1.1 case; historical v0.2 mismatch is preserved and must not be reclassified retroactively.
- Approval note: the user reported earlier team approval of v1.0. Explicit team re-approval of this v1.1 amendment has not been reported.
