"""Read explicitly selected, repository-contained prompt references."""
from pathlib import Path

MAX_BYTES = 100_000


def read_references(paths: list[str], root: Path) -> dict[str, str]:
    root = root.resolve()
    result = {}
    total = 0
    for name in paths:
        relative = Path(name)
        path = (root / relative).resolve()
        if relative.is_absolute() or not path.is_relative_to(root):
            raise ValueError(f"Reference must be inside the repository: {name}")
        if path.suffix.lower() not in (".md", ".txt", ".json") or not path.is_file():
            raise ValueError(f"Expected a text reference: {name}")
        total += path.stat().st_size
        if total > MAX_BYTES:
            raise ValueError("Reference material exceeds 100 KB")
        result[relative.as_posix()] = path.read_text("utf-8")
    return result
