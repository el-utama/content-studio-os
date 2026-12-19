"""Resolve and verify private release evidence without trusting supplied paths."""
import json
from pathlib import Path, PureWindowsPath
import re
from engine.quality.fingerprints import file_hash

SHA256 = re.compile(r"^[0-9a-f]{64}$")


def read_json(path: Path) -> object:
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid(value):
        raise ValueError(f"Invalid JSON number: {value}")

    return json.loads(path.read_text("utf-8"), object_pairs_hook=unique, parse_constant=invalid)


def verified_file(ref: object, root: Path, suffix: str) -> Path:
    if not isinstance(ref, dict):
        raise ValueError("Expected a file reference")
    name, digest = ref.get("path"), ref.get("sha256")
    if not isinstance(name, str) or not name or not isinstance(digest, str) or not SHA256.fullmatch(digest):
        raise ValueError("Expected relative path and SHA-256")
    relative = Path(name)
    if relative.is_absolute() or PureWindowsPath(name).is_absolute() or "\\" in name or ".." in relative.parts:
        raise ValueError("Evidence path must be relative and contain no traversal")
    root = root.resolve()
    base = root / "projects"
    path = (root / relative).resolve()
    if base.is_symlink() or not path.is_relative_to(base) or path.suffix.lower() != suffix or not path.is_file():
        raise ValueError("Evidence must be an existing file under projects/")
    if file_hash(path) != digest:
        raise ValueError(f"SHA-256 mismatch: {name}")
    return path
