# Classroom replay · NYU campus delivery robots

From the development checkout with the README dependencies installed:

```bash
python -m moe_runtime.archive_replay
streamlit run streamlit_app.py
```

Select **Verified local Qwen archive** (the initial view). This replays the supplied v0.4.3 candidate offline without loading a model or contacting an API. The separate OpenAI runtime tab uses its existing run directory checks.

1. **T01 baseline.** Introduce Upstein → Brittany Hall, proposed weekday lunch operation in Spring 2027. Show the seven specialist panels, their UTC timestamps, and the independent public-route hold. Clear passage and no queue are scenario assumptions.
2. **T02 queue.** Compare T01 and T02 in the table. Show the staffed pickup relocation, lunchtime observation and usable-width measurement, and dispatch pause when accessible passage fails. Read the Landscape specialist's differing advice and show where the model synthesis omitted the explicit pause.
3. **T03 authorization.** Show the distinction between technical feasibility and authorization. T03 stipulates missing permission, while actual NYU permission remains unverified. The independent gate defers public-route operation and requires separately approved off-route settings for internal work. Point out both limitations in the raw synthesis.
4. **Retest history.** Show the v0.4 context leak, v0.4.1 independent rules, v0.4.2 completed-action wording and v0.4.3 targeted correction. Open the original excerpts.
5. **Close with the evidence limits.** The 21 structurally valid records are 15 v0.4 carry-forwards plus six v0.4.3 calls. Three syntheses finished and all three independently computed gates passed. Market maturity, feasibility and benefit claims still need stronger evidence. Actual permission, route measurements, costs and staffing remain unknown, and the team freeze is pending.

The release manifest pins the original archive. Keep the ZIP and manifest together in `evidence/` when copying the project to the classroom machine.
