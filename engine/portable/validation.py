"""Strict JSON parsing and deterministic response checks."""
import json
import math
from pathlib import Path
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from engine.validation.schema import ROOT, KINDS
from engine.validation.validate import validate
from .catalog import discover
from .contracts import envelope_schema, reference_schemas


def parse_json(text: str) -> object:
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def reject(value):
        raise ValueError(f"Non-finite JSON number: {value}")

    def finite_float(value):
        parsed = float(value)
        if not math.isfinite(parsed):
            raise ValueError(f"Non-finite JSON number: {value}")
        return parsed

    return json.loads(text, object_pairs_hook=pairs, parse_constant=reject,
                      parse_float=finite_float)


def response_errors(data: object, skill: str, contract: str, root: Path = ROOT,
                    artifact_root: Path | None = None) -> list[str]:
    if skill not in discover(root):
        raise ValueError(f"Unknown skill: {skill}")
    schema = envelope_schema(skill, contract, root)
    registry = Registry()
    for uri, resource in reference_schemas(contract, root).items():
        registry = registry.with_resource(uri, Resource.from_contents(resource))
    validator = Draft202012Validator(schema, registry=registry)
    errors = [f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
              for e in validator.iter_errors(data)]
    if errors:
        return errors
    if data["status"] == "blocked":
        if any(not item.strip() for item in data["blockers"]):
            return ["Blockers must contain a reason"]
        return []
    payload = data["payload"]
    if contract == "hooks":
        normalized = [" ".join(item.casefold().split()) for item in payload["hooks"]]
        if not all(normalized) or len(normalized) != len(set(normalized)):
            return ["Hooks must be nonblank and distinct after normalization"]
    if contract == "text" and not payload["text"].strip():
        return ["Text must be nonblank"]
    if contract == "audit" and payload["status"] not in ("DRAFT", "BLOCKED"):
        return ["Portable drafts cannot claim a completed audit"]
    if contract == "production" and any(payload[key] is not None for key in
                                        ("source_path", "output_path", "tool_version")):
        return ["Portable drafts cannot claim executed production"]
    if contract in KINDS:
        return validate(contract, payload, artifact_root or root)
    return []
