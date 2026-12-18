"""Response contracts shared by prompt generation and local validation."""
from pathlib import Path
import json
from engine.validation.schema import KINDS, ROOT

CONTRACTS = ("text", "hooks", *KINDS)
DEFAULTS = {"hook-lab": "hooks", "audience-brief": "brief", "script-studio": "script"}

TEXT = {"type": "object", "properties": {"text": {"type": "string", "minLength": 1}},
        "required": ["text"], "additionalProperties": False}
HOOKS = {"type": "object", "properties": {
    "hooks": {"type": "array", "items": {"type": "string", "minLength": 1},
              "minItems": 1, "maxItems": 20, "uniqueItems": True}},
    "required": ["hooks"], "additionalProperties": False}


def contract_for(skill: str, selected: str | None = None) -> str:
    contract = selected or DEFAULTS.get(skill, "text")
    if contract not in CONTRACTS:
        raise ValueError(f"Unknown contract: {contract}")
    return contract


def payload_schema(contract: str, root: Path = ROOT) -> dict:
    if contract == "text":
        return TEXT
    if contract == "hooks":
        return HOOKS
    if contract not in KINDS:
        raise ValueError(f"Unknown contract: {contract}")
    return json.loads((root / "schemas" / f"{contract}.schema.json").read_text("utf-8"))


def envelope_schema(skill: str, contract: str, root: Path = ROOT) -> dict:
    # The payload is validated separately with the bundled schema registry.
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "properties": {
            "protocol": {"const": "1.0"},
            "skill": {"const": skill},
            "contract": {"const": contract},
            "status": {"enum": ["draft", "blocked"]},
            "payload": {"type": ["object", "null"]},
            "blockers": {"type": "array", "items": {"type": "string", "minLength": 1}},
        },
        "required": ["protocol", "skill", "contract", "status", "payload", "blockers"],
        "additionalProperties": False,
        "allOf": [
            {"if": {"properties": {"status": {"const": "draft"}}},
             "then": {"properties": {"payload": payload_schema(contract, root),
                                    "blockers": {"maxItems": 0}}},
             "else": {"properties": {"payload": {"type": "null"},
                                    "blockers": {"minItems": 1}}}}
        ],
    }


def reference_schemas(contract: str, root: Path = ROOT) -> dict:
    if contract == "script":
        return {"urn:content-studio:schema:scene:1": payload_schema("scene", root)}
    return {}
