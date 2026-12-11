"""Classroom presentation of archived observations and independent gates."""

import streamlit as st
from jsonschema import ValidationError

from .archive_replay import load_archive
from .official_replay import OFFICIAL_CASES, PAUSE, load_official
from .runtime import CASES


def comparison(cases, *, official=False):
    st.subheader("T01 baseline and T02 queue comparison")
    left, right = (cases[name] for name in CASES[:2])
    gates = [item["decision_gate"] for item in (left, right)]
    records = [item["specialists"] for item in (left, right)]
    pickups = [gate["pickup"] for gate in gates]
    st.table([
        {"Dimension": "Queue conditions", "T01": pickups[0]["basis"], "T02": pickups[1]["basis"]},
        {"Dimension": "Accessible pedestrian passage",
         "T01": "Assumed clear in the case; verify accessible passage on site.",
         "T02": "Queue reduces usable passage. Maintain the accessible pedestrian through-path."},
        {"Dimension": "Pickup arrangement", "T01": pickups[0]["action"], "T02": pickups[1]["action"]},
        {"Dimension": "Required measurements",
         "T01": "Route survey and on-site verification of clear passage.",
         "T02": pickups[1]["evidence"]},
        {"Dimension": "Dispatch pause",
         "T01": "Public route on hold; baseline gate adds no queue-specific pause rule.",
         "T02": pickups[1]["pause_when"] + ("" if official else " The raw synthesis omitted this trigger.")},
        {"Dimension": "Authorization", "T01": gates[0]["authorization"]["basis"],
         "T02": gates[1]["authorization"]["basis"]},
        {"Dimension": "Final disposition (independent gate)",
         "T01": gates[0]["disposition"], "T02": gates[1]["disposition"]},
    ])
    st.markdown("**Specialist disagreement: Landscape recommendations**")
    for column, case, entries in zip(st.columns(2), CASES, records):
        column.markdown(f"**{case}**")
        column.write(entries["emerging_technology_landscape_agent"]["output"]
                     ["recommendation_management_implication"])
    st.write("T02 Landscape recommends proceeding with a pilot. The independent gate still defers "
             "public-route operation, and the raw T02 synthesis records the disagreement.")


def testing_history(cases):
    st.subheader("Retest history")
    milestones = (
        ("v0.4", "Wrong case condition",
         "T02 Organizational Adoption imported T03’s missing-authorization assumption."),
        ("v0.4.1", "Independent case rules",
         "Added a direct authorization and pickup gate while preserving v0.4 inference inputs."),
        ("v0.4.2", "Future action reported complete",
         "Supplied active-case facts. T03 Adoption still described reopening prerequisites as documented."),
        ("v0.4.3", "Targeted retest",
         "Reframed prerequisites as pending and reran Adoption and Organizational Adoption in all three cases."),
    )
    for column, (version, title, event) in zip(st.columns(4), milestones):
        column.markdown(f"**{version}**")
        column.markdown(f"**{title}**")
        column.write(event)
    queue = cases["T02_queue"]["specialists"]["organizational_adoption_agent"]
    adoption = cases["T03_authorization"]["specialists"]["team_adoption_agent"]
    with st.expander("Original failure and correction excerpts"):
        st.markdown("**v0.4 · T02 Organizational Adoption risk finding**")
        st.text(queue["previous"]["prior_v0.4"]["risk_governance_implication"])
        st.markdown("**v0.4.2 · T03 Adoption recommendation**")
        st.text(adoption["previous"]["prior_v0.4.2"]["recommendation_management_implication"])
        st.markdown("**v0.4.3 · T03 Adoption recommendation**")
        st.text(adoption["output"]["recommendation_management_implication"])


def render_archive():
    try:
        archive = load_archive()
    except (OSError, ValueError, KeyError, TypeError, ValidationError) as exc:
        st.error(f"Archive verification failed: {exc}")
        return
    release, cfg, cases = (archive[key] for key in ("release", "configuration", "cases"))
    st.caption("Upstein → Brittany Hall · Spring 2027 proposal")
    st.info(f"Verified archive replay · v{release['version']} · Team freeze {release['team_freeze']}")
    st.write(f"Archived local Qwen inference with {cfg['model']} through llama.cpp. Replay uses saved records offline.")
    st.write(f"{release['specialist_records']} specialist records passed recorded course structure and metadata checks: "
             f"{release['carried_forward_from_v0_4']} carried forward from v0.4 and "
             f"{release['rerun_under_v0_4_3']} rerun under v0.4.3. "
             f"{release['completed_management_syntheses']} completed model syntheses and "
             f"{release['independent_case_gates']} independent decision gates.")
    selected = st.selectbox("Archived scenario", CASES)
    scenario_details(selected, cases[selected])
    comparison(cases)
    testing_history(cases)
    st.subheader("Validation limits")
    st.write("Recorded structure and metadata checks passed for all 21 outputs. "
             "The independent gates passed all three case checks. These results do not establish substantive reliability.")
    st.warning("T02 synthesis omitted an explicit dispatch pause. T03 synthesis conflated hypothetical missing "
               "authorization with actual permission status and omitted the separately approved off-route condition.")
    st.write("Some maturity, feasibility and benefit claims exceed the evidence. Actual NYU operating permission, route "
             "measurements, costs and staffing remain unverified. Team freeze confirmation is pending.")
    with st.expander("Full archived retest review"):
        st.markdown(archive["review"])


def scenario_details(selected, scenario):
    st.write(scenario["case"]["management_question"])
    st.subheader("Independent rule-based decision gate")
    gate = scenario["decision_gate"]
    st.write(gate["disposition"])
    st.write(gate["authorization"]["basis"])
    if selected == "T03_authorization":
        st.warning("Technical feasibility and permission to operate are separate. The scenario stipulates "
                   "missing permission, while actual NYU authorization remains unverified.")
        st.write(gate["authorization"]["internal_work"])
    st.json(gate, expanded=False)
    st.write("Human review required. A reviewer must verify permission, route conditions and readiness "
             "before reconsidering public-route operation.")

    st.subheader("Seven specialist outputs")
    for entry in scenario["specialists"].values():
        output, meta = entry["output"], entry["metadata"]
        with st.expander(f"{output['agent']['name']} · {entry['lineage']}"):
            st.caption(f"{output['agent']['version']} · {meta['started_utc']} → {meta['finished_utc']} UTC")
            st.write(output["recommendation_management_implication"])
            st.write(output["confidence_and_uncertainty"])
            st.json(output["evidence"])
            if output["abstention_or_more_information_needed"]:
                st.write("Missing evidence and abstentions")
                st.json(output["abstention_or_more_information_needed"])
            st.caption(f"Response ID: {meta['runtime_response_id']}")
            st.json(output, expanded=False)
    st.subheader("Raw management synthesis")
    meta = scenario["synthesis_metadata"]
    st.caption(f"{meta['started_utc']} → {meta['finished_utc']} UTC")
    st.markdown(scenario["synthesis"])
    with st.expander("Case review notes"):
        for note in scenario["review"]:
            st.write(note)


def render_official():
    try:
        official = load_official()
    except (OSError, ValueError, KeyError, TypeError, ValidationError) as exc:
        st.error(f"Official archive verification failed: {exc}")
        return
    run, freeze, cases = (official[key] for key in ("run", "freeze", "cases"))
    st.caption("Upstein → Brittany Hall · Spring 2027 proposal")
    st.info(f"{run['frozen_version']} · User-designated frozen snapshot for the formal case and demo")
    st.write(freeze["approval_scope"])
    st.write(f"{', '.join(run['run_dates_america_new_york'])} (New York) · "
             f"{run['model']} · {run['runtime']}")
    st.write(f"{run['distinct_expert_calls']} fresh specialist executions · "
             f"{run['course_validator_passes']} course validator passes · "
             f"{run['exact_expert_metadata_matches']} exact metadata matches")
    st.write(f"{run['new_syntheses']} new management syntheses · "
             f"{run['independent_decision_gates']} independent decision gates · "
             f"{run['reused_retest_outputs']} reused retest outputs")
    st.write(f"{official['identical_prior_bodies']} specialist message bodies matched the retest byte for byte. "
             "All 14 specialist calls have new runtime response IDs.")
    selected = st.selectbox("Official scenario", OFFICIAL_CASES)
    scenario_details(selected, cases[selected])
    comparison(cases, official=True)
    st.subheader("Observed T02 synthesis improvement")
    st.write("Historical T02 omitted an explicit dispatch pause. Official T02 includes this sentence:")
    st.markdown(f"> {PAUSE}")
    with st.expander("Historical T02 raw synthesis"):
        st.markdown(official["prior_t02_synthesis"])
    st.subheader("Evidence limits")
    st.write("NYU operating authorization, route measurements, staffing, costs and demand remain unverified. "
             "Proposed operating owners still require assignment.")
    st.write("Potential labor savings and shorter waits are hypotheses. Some market maturity and feasibility "
             "claims exceed the available evidence. An accountable human must review any operating decision.")
