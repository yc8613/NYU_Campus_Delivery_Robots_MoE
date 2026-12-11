"""Read-only classroom dashboard for saved robotics candidate runs."""

from pathlib import Path

import streamlit as st

from moe_runtime.runtime import CASES, ROOT, inventory, read_json, validate_run

st.set_page_config(page_title="NYU Campus Delivery Robots")
st.title("NYU Campus Delivery Robots")
package, agents = inventory()
st.caption(f"{package['package_version']} · Team confirmation pending")
case = st.selectbox("Scenario", CASES)
scenario = read_json(ROOT / "cases" / f"{case}.json")
st.write(scenario["management_question"])

with st.expander("Baseline and queue comparison"):
    for column, scenario_id in zip(st.columns(2), CASES[:2]):
        column.subheader(scenario_id)
        column.write(read_json(ROOT / "cases" / f"{scenario_id}.json")["additional_context"])

st.subheader("Replay a saved live run")
root = Path("runs")
saved = {}
for path in sorted(root.glob("*/manifest.json"), reverse=True):
    try:
        item = read_json(path)
        if item["mode"] == "live" and item["case"] == case:
            saved[path.parent.name] = path.parent
    except (ValueError, KeyError, OSError):
        continue
selected = st.selectbox("Saved run", ["Select a run", *saved])
directory = saved.get(selected)
manifest = None
if directory:
    try:
        manifest = validate_run(directory, replay=True)
    except (ValueError, KeyError, OSError) as exc:
        st.error(f"Replay verification failed: {exc}")
else:
    st.info("Select a saved live run when one is available.")

for agent, entry in agents.items():
    result = manifest["specialists"][agent] if manifest else None
    status = result["status"] if result else "No replay selected"
    with st.expander(f"{entry['metadata']['name']} · {status}"):
        st.caption(entry["metadata"]["version"])
        st.write(entry["scope_review"])
        if result:
            if status == "valid":
                data = read_json(directory / agent / "parsed.json")
                st.write(data["confidence_and_uncertainty"])
                st.json(data["evidence"])
                st.json(data)
            st.json(result["attempts"])

st.subheader("Management synthesis")
if manifest:
    synthesis = read_json(directory / "synthesis.json")
    st.write(synthesis["status"])
    st.write(synthesis["authorization"])
    st.text(synthesis["advice"] or "Synthesis unavailable.")
    with st.expander("Execution log"):
        st.json(manifest)
    st.download_button("Download synthesis", (directory / "synthesis.json").read_bytes(),
                       file_name="synthesis.json", mime="application/json")
st.subheader("Human review")
st.write("An accountable reviewer may accept, modify, reject, or request more evidence. "
         "Verified authorization is required before field operation.")
