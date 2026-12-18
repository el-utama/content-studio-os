"""Check local Markdown links, skill metadata and task dependency graph."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check_tasks(tasks):
    errors = []
    by_id = {task["id"]: task for task in tasks}
    if len(by_id) != len(tasks):
        errors.append("Duplicate task ID")
    visiting, visited = set(), set()

    def visit(key):
        if key in visiting:
            errors.append(f"Task cycle at {key}")
            return
        if key in visited:
            return
        if key not in by_id:
            errors.append(f"Unknown dependency {key}")
            return
        visiting.add(key)
        for dep in by_id[key]["depends_on"]:
            visit(dep)
        visiting.remove(key)
        visited.add(key)

    for key in by_id:
        visit(key)
    return errors


def main():
    errors = []
    docs = [ROOT / "README.md", ROOT / ".hermes.md", ROOT / "AGENTS.md", *sorted((ROOT / "docs").rglob("*.md"))]
    for doc in docs:
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text("utf-8")):
            if "://" in link or link.startswith("#"):
                continue
            if not (doc.parent / link.split("#")[0]).exists():
                errors.append(f"{doc.relative_to(ROOT)}: missing {link}")
    names = set()
    for skill in (ROOT / "skills").rglob("SKILL.md"):
        text = skill.read_text("utf-8")
        front = text.split("---", 2)
        if not text.startswith("---\n") or len(front) < 3:
            errors.append(f"{skill}: missing frontmatter")
            continue
        name = re.search(r"^name: ([a-z0-9-]+)$", front[1], re.M)
        if not name or name.group(1) != skill.parent.name:
            errors.append(f"{skill}: name must match directory")
        elif name.group(1) in names:
            errors.append(f"{skill}: duplicate skill name")
        else:
            names.add(name.group(1))
        if not re.search(r"^description: .+", front[1], re.M):
            errors.append(f"{skill}: description required")
    tasks = json.loads((ROOT / "docs/tracking/tasks.json").read_text("utf-8"))["tasks"]
    errors.extend(check_tasks(tasks))
    print(json.dumps({"valid": not errors, "errors": errors}, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
