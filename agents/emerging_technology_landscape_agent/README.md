# Assignment 8 — Emerging Technology Landscape Agent

Student working copy built from MASY1800_ET_Agent_Scaffold_v1_0. Core is frozen.

Primary: Agentic AI for human-reviewed retail customer support. Contrast 1: hospital administration. Contrast 2: budget-constrained small retailer (optional).

## Run from scaffold root
```bash
python tools/check_frozen_core.py
python tools/build_prompt.py --agent agents/emerging_technology_landscape_agent --case agents/emerging_technology_landscape_agent/cases/primary.json
python tools/build_prompt.py --agent agents/emerging_technology_landscape_agent --case agents/emerging_technology_landscape_agent/cases/contrast_1.json
```
Paste each generated work/*_prompt.txt into a **new ChatGPT conversation**, save unedited JSON in agents/emerging_technology_landscape_agent/responses/, and validate with `python tools/validate_response.py --help` to check exact arguments. Record actual failures, revisions, and original-source checks. Do not claim tests were run before they are.
