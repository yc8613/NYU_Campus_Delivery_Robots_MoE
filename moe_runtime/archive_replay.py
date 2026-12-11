"""Verify and read the original local Qwen evidence without executing inference."""

import csv
import json
from io import BytesIO, StringIO
from zipfile import ZipFile

from .runtime import CASES, ROOT, digest, inventory, read_json, validate_response

RELEASE = ROOT / "evidence" / "RELEASE_MANIFEST.json"
PREFIX = "Sapphire_v0.4.3_Retest_Evidence/"
SOURCE_PREFIX = "Sapphire_MoE_Working_Package/"
RERUN_AGENTS = {"organizational_adoption_agent", "team_adoption_agent"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_message(files, key, output_path, label=""):
    meta = json.loads(files[f"validation/{key}.json"])
    envelope = files[f"raw_http/{key}.json"]
    request = files[f"exact_requests/{key}.txt"]
    output = files[output_path]
    response = json.loads(envelope)
    choice = response["choices"][0]
    require(
        choice["message"]["content"].encode() == output
        and choice["finish_reason"] == meta["finish_reason"] == "stop"
        and response["model"] == meta["response_model"]
        and response["id"] == meta["runtime_response_id"]
        and digest(output) == meta["raw_output_sha256"]
        and digest(request) == meta["request_sha256"]
        and digest(envelope) == meta["response_envelope_sha256"],
        f"Recorded response mismatch: {label}{key}",
    )
    return meta, request, output


def verified_members(archive, archive_sha256, prefix):
    raw = archive.read_bytes()
    require(digest(raw) == archive_sha256, "Evidence archive SHA-256 mismatch")
    with ZipFile(BytesIO(raw)) as bundle:
        names = bundle.namelist()
        require(len(names) == len(set(names)) and all(n.startswith(prefix) for n in names),
                "Unexpected evidence ZIP inventory")
        files = {name.removeprefix(prefix): bundle.read(name) for name in names}
    hashes = dict(line.split("  ", 1)[::-1] for line in files.pop("SHA256SUMS.txt").decode().splitlines())
    require(hashes == {name: digest(data) for name, data in files.items()}, "Evidence member SHA-256 mismatch")

    return files


def load_archive(path=None):
    release = read_json(RELEASE)["historical_retest"]
    archive = path if path is not None else RELEASE.parent / release["archive"]
    files = verified_members(archive, release["archive_sha256"], PREFIX)
    cfg = json.loads(files["validation/run_configuration.json"])
    source = files["source/Sapphire_MoE_Robotics_Run_Package_v0.4.3.zip"]
    v04 = files["source/Sapphire_MoE_Robotics_Run_Package_v0.4.zip"]
    v042 = files["source/Sapphire_MoE_Robotics_Run_Package_v0.4.2.zip"]
    provenance = json.loads(files["validation/PROVENANCE.json"])
    require(digest(v04) == provenance["earlier_v0_4_inference_archive_sha256"]
            and digest(v042) == provenance["intermediate_v0_4_2_archive_sha256"]
            and digest(source) == provenance["revised_run_archive_sha256"], "Inference package provenance mismatch")
    require(digest(source) == cfg["source_zip_sha256"]
            and digest(files["SHARED_EVIDENCE.md"]) == cfg["evidence_sha256"], "Source or evidence drift")

    _, canonical = inventory()
    expected = {f"{case}__{name}" for case in CASES for name in canonical}
    lineage = json.loads(files["validation/EXECUTION_LINEAGE.json"])
    rows = {f"{row['case']}__{row['agent']}": row for row in csv.DictReader(
        StringIO(files["validation/RUN_VALIDATION.csv"].decode())
    )}
    require(set(lineage) == set(rows) == expected, "Specialist inventory mismatch")
    schema = json.loads(files["validation/output_schema.json"])
    require(schema == read_json(ROOT / "core/output_schema.json"), "Archived schema differs from frozen schema")
    reviews = json.loads(files["validation/substantive_review.json"])
    result = {"release": release, "configuration": cfg, "cases": {}, "review": files[
        "validation/RETEST_REVIEW.md"
    ].decode()}
    shared_appendix = None
    counts = {"carried_forward": 0, "rerun": 0}
    with (ZipFile(BytesIO(source)) as final_source, ZipFile(BytesIO(v04)) as earlier,
          ZipFile(BytesIO(v042)) as intermediate):
        for protected in ("core/input_schema.json", "core/output_schema.json",
                          "core/common_instructions.md", "FROZEN_CORE_SHA256.txt"):
            require(final_source.read(SOURCE_PREFIX + protected) == (ROOT / protected).read_bytes(),
                    f"Archived protected file differs from runtime: {protected}")
        version_manifest = json.loads(final_source.read(SOURCE_PREFIX + "records/manifest.json"))
        archived_agents = {entry["agent"]: entry["metadata"] for entry in version_manifest["agents"]}
        require(set(archived_agents) == set(canonical), "Archived specialist IDs differ from runtime")
        for case in CASES:
            case_path = f"cases/{case}.json"
            case_bytes = files[case_path]
            require(case_bytes == (ROOT / case_path).read_bytes() == final_source.read(SOURCE_PREFIX + case_path),
                    f"Case input drift: {case}")
            synth_key = f"{case}__synthesis"
            synth_meta, synth_request, synth_raw = verify_message(files, synth_key, f"summaries/{synth_key}.md")
            gate_raw = files[f"decision_gates/{case}.json"]
            gate = json.loads(gate_raw)
            require(case_bytes in synth_request and gate_raw in synth_request
                    and files["SHARED_EVIDENCE.md"].strip() in synth_request
                    and synth_meta["response_model"] == cfg["model"],
                    f"Synthesis case, gate, or evidence mismatch: {case}")
            item = {"case": json.loads(case_bytes), "specialists": {}, "synthesis": synth_raw.decode(),
                    "synthesis_metadata": synth_meta, "decision_gate": gate, "review": reviews[case]}
            result["cases"][case] = item
            for name in canonical:
                key = f"{case}__{name}"
                meta, request, output = verify_message(files, key, f"raw_outputs/{key}.json")
                packet = SOURCE_PREFIX + f"prompts/{key}.txt"
                prompt, old_prompt = final_source.read(packet), earlier.read(packet)
                row, entry = rows[key], lineage[key]
                appendix = request.removeprefix(prompt).split(b"\n# Only the active case controls the decision", 1)[0].rstrip()
                require(
                    request.startswith(prompt + b"\n\n# Shared evidence for this run\n")
                    and (shared_appendix is None or shared_appendix == appendix)
                    and files["SHARED_EVIDENCE.md"].strip() in appendix
                    and digest(prompt) == meta["source_prompt_sha256"] == entry["final_prompt_sha256"]
                    and digest(old_prompt) == entry["previous_prompt_sha256"],
                    f"Prompt or evidence appendix mismatch: {key}",
                )
                shared_appendix = appendix
                metadata = archived_agents[name]
                data = validate_response(output, metadata, schema)
                require(
                    data["agent"] == meta["expected_agent"] == metadata
                    and set(data) == set(schema["properties"])
                    and all(str(meta[field]) == value for field, value in row.items())
                    and meta["basic_validator_exit"] == 0 and meta["agent_metadata_exact_match"]
                    and meta["exact_top_level_keys"] and meta["response_model"] == cfg["model"],
                    f"Recorded structural or metadata checks disagree: {key}",
                )
                require((f"### {key}\n".encode() + output) in synth_request,
                        f"Synthesis request omitted specialist reference: {key}")
                if name in RERUN_AGENTS:
                    previous = {}
                    for folder, version_zip in (("prior_v0.4", earlier), ("prior_v0.4.2", intermediate)):
                        prior = {p.removeprefix(folder + "/"): v for p, v in files.items()
                                 if p.startswith(folder + "/")}
                        prior_meta, prior_request, prior_output = verify_message(
                            prior, key, f"raw_outputs/{key}.json", folder + "/"
                        )
                        prior_prompt = version_zip.read(packet)
                        require(prior_request.startswith(prior_prompt + appendix)
                                and digest(prior_prompt) == prior_meta["source_prompt_sha256"],
                                f"Historical packet mismatch: {folder}/{key}")
                        previous[folder] = json.loads(prior_output)
                        if folder == "prior_v0.4":
                            require(digest(prior_output) == entry["recorded_output_sha256"],
                                    f"Superseded lineage digest mismatch: {key}")
                    require(entry["classification"] == "superseded_v0.4" and prompt != old_prompt,
                            f"Rerun lineage mismatch: {key}")
                    counts["rerun"] += 1
                else:
                    require(entry["classification"] == "carried_forward_v0.4" and prompt == old_prompt
                            and digest(output) == entry["recorded_output_sha256"],
                            f"Carry-forward lineage mismatch: {key}")
                    previous = {}
                    counts["carried_forward"] += 1
                item["specialists"][name] = {"output": data, "metadata": meta, "previous": previous,
                                             "lineage": "v0.4.3 rerun" if previous else "v0.4 carry-forward"}
    require(counts == {"carried_forward": release["carried_forward_from_v0_4"],
                       "rerun": release["rerun_under_v0_4_3"]}
            and sum(counts.values()) == release["specialist_records"]
            and len(result["cases"]) == release["completed_management_syntheses"] == release["independent_case_gates"],
            "Release lineage counts mismatch")
    return result


if __name__ == "__main__":
    verified = load_archive()["release"]
    print(f"Verified {verified['specialist_records']} local Qwen outputs, "
          f"{verified['completed_management_syntheses']} syntheses and "
          f"{verified['independent_case_gates']} archived gate records.")
