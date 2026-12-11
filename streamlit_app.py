"""Read-only classroom dashboard for saved robotics candidate runs."""

from pathlib import Path

import streamlit as st

from jsonschema import ValidationError

from moe_runtime.archive_dashboard import render_archive, render_official
from moe_runtime.runtime import CASES, ROOT, inventory, read_json, validate_run

def saved_live_runs(root):
    for path in sorted(root.glob("*/manifest.json"), reverse=True):
        try:
            manifest = read_json(path)
            if manifest["mode"] == "live" and manifest["case"] in CASES:
                yield (manifest["case"], path.parent.name), path.parent
        except (ValueError, KeyError, TypeError, OSError):
            continue


def open_replay(directory, expected_case):
    try:
        manifest = validate_run(directory, replay=True)
        if manifest["case"] != expected_case:
            raise ValueError("Saved case does not match the selected scenario")
        return manifest
    except (ValueError, KeyError, TypeError, ValidationError, OSError) as exc:
        st.error(f"Replay verification failed: {exc}")
        return None


def comparison_column(directory, manifest):
    synthesis = read_json(directory / "synthesis.json")
    st.caption(f"Saved live run · {directory.name} · {synthesis['status']}")
    st.write(synthesis["authorization"])
    positions = synthesis.get("specialist_positions")
    if positions is None:
        st.info("This earlier run uses free-text synthesis. Review the saved outputs below.")
    advice = synthesis["advice"]
    if isinstance(advice, dict):
        for key, title in (
            ("accessibility_risks", "Accessibility risks"),
            ("evidence_gaps", "Evidence gaps"),
            ("operating_conditions", "Operating conditions"),
            ("disagreements", "Reported disagreements"),
        ):
            st.markdown(f"**{title}**")
            rows = advice[key]
            if not rows:
                st.write("No entries reported in the candidate synthesis.")
            for row in rows:
                st.text(f"{row['finding']} [{', '.join(row['specialists'])}]")
        st.markdown("**Management recommendation · pending human review**")
        st.text(f"{advice['recommended_next_step']} — {advice['rationale']}")
    else:
        st.markdown("**Management synthesis · pending human review**")
        st.text(advice or "Synthesis unavailable.")
    if synthesis["missing_or_invalid"]:
        st.write("Missing or invalid specialists")
        st.json(synthesis["missing_or_invalid"])
    with st.expander(f"Specialist positions and gaps · {manifest['case']}"):
        for name, status in manifest["specialists"].items():
            st.markdown(f"**{name}**")
            if status["status"] == "valid":
                recorded = positions[name] if positions is not None else read_json(directory / name / "parsed.json")
                st.json(recorded)
            else:
                st.write(status["status"])


st.set_page_config(page_title="Group 2", layout="wide")
st.title("Group 2")
st.caption("NYU Campus Delivery Robots")
mode = st.radio("Replay source", (
    "Official Frozen v0.4.3 Run", "Historical v0.4–v0.4.3 Retest Evidence", "Saved OpenAI Runtime Runs",
), horizontal=True)
if mode == "Official Frozen v0.4.3 Run":
    render_official()
    st.stop()
if mode == "Historical v0.4–v0.4.3 Retest Evidence":
    render_archive()
    st.stop()
package, agents = inventory()
st.caption(f"{package['package_version']} · Team confirmation pending")
case = st.selectbox("Scenario", CASES)
scenario = read_json(ROOT / "cases" / f"{case}.json")
st.write(scenario["management_question"])

root = Path("runs")
saved = dict(saved_live_runs(root))

with st.expander("Compare T01 and T02 saved outputs", expanded=True):
    selected_runs = []
    for column, scenario_id in zip(st.columns(2), CASES[:2]):
        with column:
            st.subheader(scenario_id)
            st.write(read_json(ROOT / "cases" / f"{scenario_id}.json")["additional_context"])
            labels = [label for candidate, label in saved if candidate == scenario_id]
            label = st.selectbox(f"{scenario_id} saved live run", [None, *labels],
                                 format_func=lambda value: value or "Select a run")
            directory = saved.get((scenario_id, label))
            if directory is not None:
                verified = open_replay(directory, scenario_id)
                if verified is not None:
                    comparison_column(directory, verified)
                    selected_runs.append(verified)
            elif not labels:
                st.info("No saved live run available for this scenario.")
    if len(selected_runs) == 2:
        left, right = selected_runs
        fields = ("evidence_packet_id", "evidence_cutoff", "requested_model", "code_commit")
        differing = [field for field in fields if left[field] != right[field]]
        if left["files"].get("evidence.txt") != right["files"].get("evidence.txt"):
            differing.append("evidence packet contents")
        if differing:
            st.warning("Run settings differ: " + ", ".join(differing)
                       + ". Differences cannot be attributed to queue conditions alone.")
        else:
            st.caption("Run settings match. Compare recorded findings and conditions before drawing conclusions.")

st.subheader("Replay a saved live run")
labels = [label for scenario_id, label in saved if scenario_id == case]
selected = st.selectbox("Saved run", [None, *labels], format_func=lambda value: value or "Select a run")
directory = saved.get((case, selected))
manifest = open_replay(directory, case) if directory is not None else None
if directory is None:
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
    if isinstance(synthesis["advice"], dict):
        st.json(synthesis["advice"])
    else:
        st.text(synthesis["advice"] or "Synthesis unavailable.")
    if synthesis.get("error"):
        st.error(synthesis["error"])
    with st.expander("Execution log"):
        st.json(manifest)
    st.download_button("Download synthesis", (directory / "synthesis.json").read_bytes(),
                       file_name="synthesis.json", mime="application/json")
st.subheader("Human review")
st.write("An accountable reviewer may accept, modify, reject, or request more evidence. "
         "Verified authorization is required before field operation.")
