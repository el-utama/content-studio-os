"""Load bundled JSON Schemas without network retrieval."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[2]
KINDS = ("brief", "evidence", "scene", "script", "production", "audit")


def validators(schema_dir: Path | None = None) -> dict:
    folder = schema_dir or ROOT / "schemas"
    schemas = {}
    registry = Registry()
    for kind in KINDS:
        schema = json.loads((folder / f"{kind}.schema.json").read_text("utf-8"))
        Draft202012Validator.check_schema(schema)
        schemas[kind] = schema
        registry = registry.with_resource(schema["$id"], Resource.from_contents(schema))
    return {kind: Draft202012Validator(schema, registry=registry)
            for kind, schema in schemas.items()}
