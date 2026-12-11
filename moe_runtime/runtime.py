"""Compose reproducible packets and persist candidate run evidence."""

import hashlib
import json
import subprocess
import sys
import uuid
from datetime import date, datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

from .synthesis import FIELD_OPERATION, HUMAN_GATE, SCHEMA, authorization, specialist_record, validate_advice

ROOT = Path(__file__).resolve().parents[1]
CASES = ("T01_baseline", "T02_queue", "T03_authorization")


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def check_core():
    return subprocess.check_output(
        [sys.executable, str(ROOT / "tools/check_frozen_core.py")], cwd=ROOT, text=True
    ).strip()


def inventory():
    manifest = read_json(ROOT / "records/manifest.json")
    agents = {entry["agent"]: entry for entry in manifest["agents"]}
    if len(manifest["agents"]) != 7 or len(agents) != 7:
        raise ValueError("Expected seven unique manifest specialists")
    for name, entry in agents.items():
        if Path(name).name != name or not name.endswith("_agent"):
            raise ValueError(f"Invalid specialist ID: {name}")
        if read_json(ROOT / "agents" / name / "agent_metadata.json") != entry["metadata"]:
            raise ValueError(f"Manifest metadata mismatch: {name}")
    return manifest, agents


def compose(case, agent, destination, case_path=None):
    destination = destination.resolve()
    subprocess.run(
        [sys.executable, str(ROOT / "tools/build_prompt.py"), "--case",
         str(case_path or ROOT / "cases" / f"{case}.json"), "--agent", f"agents/{agent}",
         "--out", str(destination)],
        cwd=ROOT, check=True, stdout=subprocess.DEVNULL,
    )
    return destination.read_bytes()


def validate_response(raw, metadata, schema):
    data = json.loads(raw)
    Draft202012Validator(schema).validate(data)
    if any(data["agent"][key] != metadata[key] for key in ("name", "specialty", "version")):
        raise ValueError("Specialist identity does not match manifest metadata")
    for entry in data["evidence"]:
        if any(not entry[key].strip() for key in ("claim", "source_or_reference", "date_or_recency")):
            raise ValueError("Evidence requires a claim, reference and date or recency")
    return data


def new_directory(parent):
    directory = Path(parent).resolve() / f"{datetime.now(timezone.utc):%Y%m%dT%H%M%S%fZ}-{uuid.uuid4().hex[:8]}"
    directory.mkdir(parents=True, exist_ok=False)
    return directory


def dry_run(parent):
    check_core()
    _, agents = inventory()
    directory = new_directory(parent)
    expected = read_json(ROOT / "records/PACKAGE_VERIFICATION.json")["packets"]
    if set(expected) != {f"{case}__{name}.txt" for case in CASES for name in agents}:
        raise ValueError("Package verification inventory differs from runtime routes")
    for filename, record in expected.items():
        raw = compose(record["case"], record["agent"], directory / filename)
        if (digest(raw) != record["sha256"] or raw != (ROOT / "prompts" / filename).read_bytes()
                or record["agent_version"] != agents[record["agent"]]["metadata"]["version"]):
            raise ValueError(f"Prompt drift: {filename}")
    return directory


def evidence_text(mode, packet_id, cutoff, evidence):
    if mode == "live":
        if not packet_id or not packet_id.strip() or not evidence or not evidence.strip():
            raise ValueError("Live mode requires a nonempty evidence packet and ID")
        try:
            if date.fromisoformat(cutoff or "").isoformat() != cutoff:
                raise ValueError
        except ValueError as exc:
            raise ValueError("Live mode requires an evidence cutoff in YYYY-MM-DD format") from exc
    return evidence.decode("utf-8") if evidence is not None else "No external evidence packet supplied."


def run(case, parent, call, *, mode, model, packet_id=None, cutoff=None, evidence=None):
    if case not in CASES or mode not in ("live", "mock"):
        raise ValueError("Unknown case or execution mode")
    packet_text = evidence_text(mode, packet_id, cutoff, evidence)
    core = check_core()
    package, agents = inventory()
    case_raw = (ROOT / "cases" / f"{case}.json").read_bytes()
    case_data = json.loads(case_raw)
    Draft202012Validator(read_json(ROOT / "core/input_schema.json")).validate(case_data)
    schema = read_json(ROOT / "core/output_schema.json")
    directory = new_directory(parent)
    started = now()
    (directory / "case.json").write_bytes(case_raw)
    write_json(directory / "output_schema.json", schema)
    write_json(directory / "execution.json", {"mode": mode, "case": case})
    results, valid = {}, {}
    if evidence is not None:
        (directory / "evidence.txt").write_bytes(evidence)
    evidence_context = (
        f"\n# SHARED EVIDENCE\nPacket: {packet_id}\nCutoff: {cutoff}\n"
        + packet_text
    )
    for name, entry in agents.items():
        target = directory / name
        target.mkdir()
        prompt = compose(case, name, target / "prompt.txt", directory / "case.json")
        sent = prompt.decode("utf-8") + evidence_context
        (target / "request.txt").write_bytes(sent.encode("utf-8"))
        status = {"status": "failed", "metadata": entry["metadata"], "approval": entry["approval"],
                  "scope_review": entry["scope_review"], "started_at": now(),
                  "prompt_sha256": digest(prompt), "attempts": []}
        results[name] = status
        for attempt in (1, 2):
            record = {"attempt": attempt, "started_at": now()}
            status["attempts"].append(record)
            try:
                raw, response_model = call(sent)
                record["model"] = response_model
                (target / f"raw-{attempt}.txt").write_bytes(raw.encode("utf-8"))
                data = validate_response(raw, entry["metadata"], schema)
                write_json(target / "parsed.json", data)
                valid[name] = data
                status.update(status="valid", valid_attempt=attempt)
                break
            except (TransientError, json.JSONDecodeError) as exc:
                record["error"] = str(exc)
            except (ValueError, ValidationError, ProviderError) as exc:
                record["error"] = exc.message if isinstance(exc, ValidationError) else str(exc)
                break
            finally:
                record["finished_at"] = now()
    positions = specialist_record(valid)
    synthesis = {"status": "incomplete", "authorization": authorization(case), "human_gate": HUMAN_GATE,
                 "field_operation": FIELD_OPERATION, "human_decision": "pending",
                 "missing_or_invalid": [name for name in agents if name not in valid],
                 "scope_review_required": ["team_adoption_agent"], "advice": None,
                 "specialist_positions": positions}
    if len(valid) == len(agents):
        template = (ROOT / "records/synthesis_prompt.txt").read_text(encoding="utf-8")
        request = (
            template + "\n" + authorization(case) + "\n" + HUMAN_GATE + "\n" + evidence_context
            + "\nReturn one JSON object conforming to this schema. Cite only supplied specialist IDs. "
            "Surface every specialist's evidence gaps and flag empty evidence as a gap. Include accessibility "
            "risks and operating conditions or explicitly state what is unknown. Describe material conflicts "
            "using at least two specialist IDs. Leave disagreements empty only when none were identified. "
            "All next steps must stay outside field operation.\n"
            + json.dumps(SCHEMA, ensure_ascii=False) + "\n"
            + json.dumps({"case": case_data, "specialists": valid}, ensure_ascii=False, indent=2)
        )
        (directory / "synthesis_request.txt").write_bytes(request.encode("utf-8"))
        synthesis["started_at"] = now()
        try:
            raw, synthesis_model = call(request)
            (directory / "synthesis_raw.txt").write_bytes(raw.encode("utf-8"))
            synthesis["model"] = synthesis_model
            advice = json.loads(raw)
            validate_advice(advice, positions)
            synthesis.update(status="candidate_requires_review", advice=advice)
        except (ValueError, ProviderError, ValidationError) as exc:
            synthesis.update(status="failed", error=exc.message if isinstance(exc, ValidationError) else str(exc))
        synthesis["finished_at"] = now()
    write_json(directory / "synthesis.json", synthesis)
    snapshot = {str(p.relative_to(directory)): digest(p.read_bytes())
                for p in sorted(directory.rglob("*")) if p.is_file()}
    # A portable submission ZIP has no checkout metadata.
    code_commit = working_tree_dirty = None
    if (ROOT / ".git").exists():
        code_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        working_tree_dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT))
    write_json(directory / "manifest.json", {
        "format": 2, "mode": mode, "case": case, "candidate_version": package["package_version"],
        "started_at": started, "finished_at": now(), "requested_model": model, "temperature": None,
        "core_check": core, "core_manifest_sha256": digest((ROOT / "FROZEN_CORE_SHA256.txt").read_bytes()),
        "code_commit": code_commit, "working_tree_dirty": working_tree_dirty,
        "evidence_packet_id": packet_id, "evidence_cutoff": cutoff, "specialists": results,
        "synthesis_status": synthesis["status"], "files": snapshot,
    })
    return directory


def validate_run(directory, *, replay=False):
    directory = Path(directory)
    manifest = read_json(directory / "manifest.json")
    if manifest["format"] not in (1, 2) or manifest["mode"] not in ("live", "mock"):
        raise ValueError("Unsupported run manifest")
    if replay and manifest["mode"] != "live":
        raise ValueError("Replay requires a saved live run")
    if replay:
        check_core()
    if manifest["case"] not in CASES:
        raise ValueError("Unknown saved case")
    case_raw = (directory / "case.json").read_bytes()
    if replay and (case_raw != (ROOT / "cases" / f'{manifest["case"]}.json').read_bytes()
                   or manifest["candidate_version"] != inventory()[0]["package_version"]
                   or manifest["core_manifest_sha256"] != digest((ROOT / "FROZEN_CORE_SHA256.txt").read_bytes())):
        raise ValueError("Saved case or frozen package differs from this checkout")
    actual = {str(p.relative_to(directory)): digest(p.read_bytes())
              for p in directory.rglob("*") if p.is_file() and p != directory / "manifest.json"}
    if actual != manifest["files"]:
        raise ValueError("Run artifact digests or inventory differ from the manifest")
    schema = read_json(directory / "output_schema.json")
    if schema != read_json(ROOT / "core/output_schema.json"):
        raise ValueError("Saved output schema differs from the frozen schema")
    _, agents = inventory()
    if set(manifest["specialists"]) != set(agents):
        raise ValueError("Saved run does not account for all seven specialists")
    packets = read_json(ROOT / "records/PACKAGE_VERIFICATION.json")["packets"]
    valid = {}
    for name, result in manifest["specialists"].items():
        if result["metadata"] != agents[name]["metadata"]:
            raise ValueError(f"Specialist metadata drift: {name}")
        target = directory / name
        if digest((target / "prompt.txt").read_bytes()) != result["prompt_sha256"]:
            raise ValueError(f"Prompt digest mismatch: {name}")
        if replay and result["prompt_sha256"] != packets[f'{manifest["case"]}__{name}.txt']["sha256"]:
            raise ValueError(f"Saved prompt differs from the verified package: {name}")
        if result["status"] == "valid":
            response = validate_response((target / f'raw-{result["valid_attempt"]}.txt').read_bytes(),
                                         result["metadata"], schema)
            if response != read_json(target / "parsed.json"):
                raise ValueError(f"Parsed response mismatch: {name}")
            valid[name] = response
    synthesis = read_json(directory / "synthesis.json")
    if (synthesis["status"] != manifest["synthesis_status"]
            or set(synthesis["missing_or_invalid"]) != set(agents) - valid.keys()
            or (len(valid) != len(agents) and
                (synthesis["status"] != "incomplete" or synthesis["advice"] is not None))):
        raise ValueError("Synthesis conflicts with specialist execution status")
    if manifest["format"] == 2:
        if read_json(directory / "execution.json") != {"mode": manifest["mode"], "case": manifest["case"]}:
            raise ValueError("Execution artifact disagrees with manifest case or mode")
        positions = specialist_record(valid)
        if (synthesis["authorization"] != authorization(manifest["case"])
                or synthesis["field_operation"] != FIELD_OPERATION
                or synthesis["human_decision"] != "pending" or synthesis["human_gate"] != HUMAN_GATE
                or synthesis["specialist_positions"] != positions):
            raise ValueError("Synthesis altered the authorization boundary or specialist record")
        if synthesis["status"] == "candidate_requires_review":
            validate_advice(synthesis["advice"], positions)
            if synthesis["advice"] != read_json(directory / "synthesis_raw.txt"):
                raise ValueError("Validated synthesis differs from raw model response")
        elif synthesis["status"] not in ("incomplete", "failed") or synthesis["advice"] is not None:
            raise ValueError("Invalid synthesis status or advice")
    return manifest


class ProviderError(Exception):
    """A model request failed."""


class TransientError(ProviderError):
    """A transport error that may succeed on retry."""
