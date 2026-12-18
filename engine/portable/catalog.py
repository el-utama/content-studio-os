"""Discover the same skill instructions used by Hermes."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]


def discover(root: Path = ROOT) -> dict[str, Path]:
    skills = {}
    for path in sorted((root / "skills").glob("**/SKILL.md")):
        text = path.read_text("utf-8")
        header = text.split("---", 2)
        match = re.search(r"^name: ([a-z0-9-]+)$", header[1], re.M) if len(header) == 3 else None
        if not text.startswith("---\n") or not match:
            raise ValueError(f"Invalid skill metadata: {path}")
        name = match.group(1)
        if name in skills:
            raise ValueError(f"Duplicate skill: {name}")
        skills[name] = path
    return skills


def instructions(name: str, root: Path = ROOT) -> str:
    skills = discover(root)
    if name not in skills:
        raise ValueError(f"Unknown skill: {name}")
    return skills[name].read_text("utf-8").split("---", 2)[2].strip()
