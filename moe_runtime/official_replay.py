"""Verify the user-designated frozen run and its fresh execution records."""

import csv
import json
from datetime import datetime
from io import BytesIO, StringIO
from zipfile import ZipFile
from zoneinfo import ZoneInfo

from .archive_replay import RELEASE, SOURCE_PREFIX, load_archive, require, verified_members, verify_message
from .runtime import CASES, ROOT, digest, read_json, validate_response

OFFICIAL_CASES = CASES[:2]
PREFIX = "Sapphire_v0.4.3_Frozen_T01_T02_Official_Run/"
PAUSE = "Staff should pause dispatch or movement whenever accessible passage cannot be maintained."


def load_official():
    release = read_json(RELEASE)
    files = verified_members(RELEASE.parent / release["primary_classroom_evidence"],
                             release["archive_sha256"], PREFIX)
    historical = load_archive()
    run = json.loads(files[release["execution_record"]])
    freeze = json.loads(files[release["freeze_record"]])
    config = json.loads(files["validation/run_configuration.json"])
    source = files[f'source/{freeze["archive_name"]}']
    require(digest(source) == freeze["archive_sha256"] == config["source_zip_sha256"] == run["source_zip_sha256"]
            and freeze["snapshot"] == run["frozen_version"]
            and freeze["package_internal_version"] == run["internal_source_version"]
            and freeze["cases"] == list(OFFICIAL_CASES)
            and freeze["preserved_retest_sha256"] == historical["release"]["archive_sha256"]
            and digest(files["SHARED_EVIDENCE.md"]) == run["evidence_sha256"] == config["evidence_sha256"]
            == freeze["evidence_sha256"]
            and config["model"] == run["model"] and config["engine"] == run["runtime"]
            and config["model_gguf_sha256"] == run["model_gguf_sha256"], "Frozen snapshot or configuration mismatch")
    schema = read_json(ROOT / "core/output_schema.json")
    require(schema == json.loads(files["validation/output_schema.json"]), "Frozen output schema mismatch")
    rows = {f"{row['case']}__{row['agent']}": row for row in csv.DictReader(
        StringIO(files["validation/RUN_VALIDATION.csv"].decode())
    )}
    prior = {row["call"]: row for row in csv.DictReader(
        StringIO(files["validation/PRIOR_RUN_COMPARISON.csv"].decode())
    )}
    review = json.loads(files["validation/substantive_review.json"])
    cases, records = {}, []
    same_outputs = 0
    with ZipFile(BytesIO(source)) as package:
        source_manifest = json.loads(package.read(SOURCE_PREFIX + "records/manifest.json"))
        require(source_manifest == json.loads(files["validation/specialist_versions.json"])
                and source_manifest["package_version"] == run["internal_source_version"], "Source version mismatch")
        metadata = {entry["agent"]: entry["metadata"] for entry in source_manifest["agents"]}
        expected = {f"{case}__{agent}" for case in OFFICIAL_CASES for agent in metadata}
        require(len(metadata) == 7 and set(rows) == set(prior) == expected, "Official run inventory mismatch")
        for case in OFFICIAL_CASES:
            path = f"cases/{case}.json"
            case_bytes = files[path]
            require(case_bytes == (ROOT / path).read_bytes() == package.read(SOURCE_PREFIX + path),
                    f"Official case drift: {case}")
            key = f"{case}__synthesis"
            synth_meta, request, raw = verify_message(files, key, f"summaries/{key}.md")
            gate_path = f"decision_gates/{case}.json"
            require(case_bytes in request and files[gate_path] in request
                    and files["SHARED_EVIDENCE.md"].strip() in request, f"Synthesis input mismatch: {case}")
            records.append(synth_meta)
            item = {"case": json.loads(case_bytes), "decision_gate": json.loads(files[gate_path]),
                    "specialists": {}, "synthesis": raw.decode(), "synthesis_metadata": synth_meta,
                    "review": review[case]}
            cases[case] = item
            for agent, identity in metadata.items():
                key = f"{case}__{agent}"
                meta, exact_request, output = verify_message(files, key, f"raw_outputs/{key}.json")
                records.append(meta)
                data = validate_response(output, identity, schema)
                prompt = package.read(SOURCE_PREFIX + f"prompts/{key}.txt")
                require(digest(prompt) == meta["source_prompt_sha256"]
                        and exact_request.startswith(prompt + b"\n\n# Shared evidence for this run\n")
                        and (f"### {key}\n".encode() + output) in request
                        and all(str(meta[field]) == value for field, value in rows[key].items())
                        and data["agent"] == meta["expected_agent"] == identity
                        and meta["basic_validator_exit"] == 0 and meta["agent_metadata_exact_match"]
                        and meta["exact_top_level_keys"], f"Official prompt or metadata mismatch: {key}")
                older = historical["cases"][case]["specialists"][agent]["metadata"]
                same = meta["raw_output_sha256"] == older["raw_output_sha256"]
                require(prior[key]["official_response_id"] == meta["runtime_response_id"]
                        and prior[key]["retest_response_id"] == older["runtime_response_id"]
                        and prior[key]["same_output_bytes"] == str(same)
                        and prior[key]["same_prompt_text"] == "True"
                        and meta["request_sha256"] == older["request_sha256"], f"Prior run comparison mismatch: {key}")
                same_outputs += same
                item["specialists"][agent] = {"output": data, "metadata": meta, "lineage": "Fresh official call"}
    ids = {record["runtime_response_id"] for record in records}
    historic_ids = {entry["metadata"]["runtime_response_id"] for item in historical["cases"].values()
                    for entry in item["specialists"].values()}
    require(len(ids) == len(records) and ids.isdisjoint(historic_ids), "Official response IDs are not fresh")
    ny = ZoneInfo("America/New_York")
    starts, finishes = [], []
    designation = datetime.fromisoformat(freeze["designation_recorded_at"])
    for record in records:
        start, finish = (datetime.fromisoformat(record[key]) for key in ("started_utc", "finished_utc"))
        require(designation <= start <= finish and record["response_model"] == run["model"],
                "Official execution timestamp or model mismatch")
        starts.append(start.astimezone(ny))
        finishes.append(finish.astimezone(ny))
    require(min(starts).isoformat() == run["started_new_york"]
            and max(finishes).isoformat() == run["finished_new_york"]
            and sorted({t.date().isoformat() for t in starts + finishes}) == run["run_dates_america_new_york"]
            and len(rows) == run["distinct_expert_calls"] == run["course_validator_passes"]
            == run["exact_expert_metadata_matches"] == run["complete_expert_responses"]
            and len(cases) == run["new_syntheses"] == run["complete_syntheses"] == run["independent_decision_gates"]
            and run["reused_retest_outputs"] == 0, "Official run totals or timing mismatch")
    left, right = (cases[case]["case"] for case in OFFICIAL_CASES)
    require({key for key in left.keys() | right.keys() if left.get(key) != right.get(key)} == {"additional_context"},
            "Official cases vary beyond the queue context")
    require(PAUSE in cases[OFFICIAL_CASES[1]]["synthesis"]
            and PAUSE not in historical["cases"][OFFICIAL_CASES[1]]["synthesis"], "T02 pause comparison mismatch")
    return {"run": run, "freeze": freeze, "cases": cases, "identical_prior_bodies": same_outputs,
            "prior_t02_synthesis": historical["cases"][OFFICIAL_CASES[1]]["synthesis"]}


if __name__ == "__main__":
    result = load_official()
    run = result["run"]
    print(f"Verified {run['distinct_expert_calls']} fresh official specialist calls, "
          f"{run['new_syntheses']} syntheses and {run['independent_decision_gates']} gates. "
          f"{result['identical_prior_bodies']} message bodies matched the retest; no responses were reused.")
