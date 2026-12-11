# Sapphire MoE｜NYU campus meal-delivery run candidate

Package version: 0.3-robotics-run-candidate. Upstein to Brittany Hall. This is the manual seven-expert course workflow. Team confirmation and model execution are pending. Historical responses are retained as earlier evidence.

1. Review records/ROBOTICS_RUN_PREPARATION.md, the version record and the scope caution. Confirm specialist versions and a common verified evidence packet and cutoff.
2. Run python3 tools/check_frozen_core.py from the extracted folder. The 21 case-specific prompt packets are in prompts/. Rebuild affected packets with tools/build_prompt.py after changing an input or approved specialist version.
3. Execute each packet independently using the course workflow. Save the unedited JSON in outputs/ and record case, specialist version, model, run date and evidence packet.
4. Check each response with python3 tools/validate_response.py <response.json>. Review application scope, sources, authority and general-evidence invariance manually. Check the Adoption response closely for legacy customer-service scope.
5. For each case, use the exact inputs, all seven valid responses and records/synthesis_prompt.txt to produce a management synthesis. Log the results, failures, corrections and retests in records/test_log.csv.
6. Freeze once team confirmation and tests are complete. Rerun T01 and T02 for the official case and demo.
