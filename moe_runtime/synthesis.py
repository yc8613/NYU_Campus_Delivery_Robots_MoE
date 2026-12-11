"""Management synthesis contract and application-owned authorization boundary."""

from jsonschema import Draft202012Validator

ACTIONS = ("defer_field_operation", "gather_evidence", "non_field_feasibility", "reject_for_present")
HUMAN_GATE = "Field operation requires verified authorization and an accountable human decision."
FIELD_OPERATION = "blocked_pending_verified_authorization_and_human_decision"
VIEWS = ("accessibility_risks", "evidence_gaps", "operating_conditions", "disagreements")
TEXT = {"type": "string", "pattern": r"\S"}
ROWS = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "finding": TEXT,
            "specialists": {"type": "array", "items": TEXT, "minItems": 1, "uniqueItems": True},
        },
        "required": ["finding", "specialists"],
        "additionalProperties": False,
    },
}
SCHEMA = {
    "type": "object",
    "properties": {
        "recommended_next_step": {"enum": list(ACTIONS)},
        "rationale": TEXT,
        **dict.fromkeys(VIEWS, ROWS),
    },
    "required": ["recommended_next_step", "rationale", *VIEWS],
    "additionalProperties": False,
}


def authorization(case):
    if case == "T03_authorization":
        return "Scenario assumes required authorization has not been obtained. This is hypothetical."
    return "Operating authorization is unverified."


def specialist_record(outputs):
    """Keep the original positions and gaps visible even if synthesis omits them."""
    return {
        name: {
            "recommendation": data["recommendation_management_implication"],
            "risk": data["risk_governance_implication"],
            "limitations": data["contrary_evidence_or_limitations"],
            "uncertainty": data["confidence_and_uncertainty"],
            "evidence_gaps": data["abstention_or_more_information_needed"],
            "source_count": len(data["evidence"]),
        }
        for name, data in outputs.items()
    }


def validate_advice(data, positions):
    Draft202012Validator(SCHEMA).validate(data)
    for section in VIEWS:
        for row in data[section]:
            sources = set(row["specialists"])
            if not sources <= positions.keys():
                raise ValueError(f"{section} references an unknown specialist")
            if section == "disagreements" and len(sources) < 2:
                raise ValueError("Disagreement entries require at least two specialist IDs")
    agents_with_gaps = {
        name for name, position in positions.items()
        if position["evidence_gaps"] or not position["source_count"]
    }
    covered = {name for row in data["evidence_gaps"] for name in row["specialists"]}
    if agents_with_gaps - covered:
        raise ValueError("Evidence gaps must cover every specialist reporting gaps or no evidence")
    if not data["accessibility_risks"] or not data["operating_conditions"]:
        raise ValueError("Accessibility risks and operating conditions require a finding or an explicit unknown")
