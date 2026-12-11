# Step 3 — Hospital contrast and revision record (2026-11-23)

## Test provenance
Primary: `responses/primary_response_v0_1.json` (existing Step 2 baseline). Contrast: `responses/contrast_1_response_v0_1.json` (generated for the uploaded hospital case). Both are structured ChatGPT-assisted outputs; the validator checks structure, not factual correctness. General ET finding was held text-identical deliberately for the shared cutoff.

## Appropriately stable
General Agentic AI maturity is task-dependent; autonomous reliability and cost superiority are unverified. NIST and OWASP guidance are relevant governance references, not proof of performance.

## Appropriately changed
Retail prioritizes CRM/knowledge-base integration, cost per resolved ticket, escalation and customer experience; strongest alternative is scripted routing plus RAG-assisted drafting. Hospital prioritizes PHI, identity matching, EHR access/auditability, patient-impact escalation, institutional review; strongest alternative is existing EHR workflow rules/templates plus staff review. Retail permits a bounded human-reviewed pilot; hospital first requires formal privacy/security and EHR review.

## Genuine weakness identified
The primary v0.1 output claimed a landscape position without verified sector-specific benchmarks, independent vendor comparison, or real pilot results. The contrast also lacks independent hospital outcome evidence. Thus the radar is useful for framing but insufficient for claims of relative maturity, leadership or ROI. No false claim of an actual failed run is made.

## Revision
Appended a v0.2 evidence-coverage gate to student-editable `specialist_instructions.md`. Require VERIFIED / SCENARIO ASSUMPTION / INFERENCE / EVIDENCE GAP classification for priority claims; mark unverified original-source update dates; abstain from market ranking, ROI and legal compliance claims. The baseline outputs remain preserved. Future fresh runs are needed to establish whether v0.2 improves behavior.

## Limitations and next action
HHS URL and update date require live primary-source confirmation; no patient records or actual hospital were accessed. Run new v0.2 prompt packets in separate conversations and save raw responses before comparing with v0.1.
