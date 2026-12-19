"""Check V1 release prerequisites without publishing or tagging."""
import argparse
import json
from pathlib import Path
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.release.artifacts import read_json
from engine.release.gate import live_evidence_errors, task_gate


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, default=Path("projects/release-evidence/m5-live.json"),
                        help="Local live evidence manifest relative to the repo")
    args = parser.parse_args()
    tasks = read_json(ROOT / "docs/tracking/tasks.json")["tasks"]
    blockers = task_gate(tasks, ROOT)
    path = (ROOT / args.evidence).resolve()
    if not path.is_relative_to(ROOT / "projects"):
        blockers.append("Live evidence manifest must be under projects/")
    else:
        try:
            data = read_json(path) if path.is_file() else None
            blockers.extend(live_evidence_errors(data, ROOT))
        except (OSError, ValueError) as exc:
            blockers.append(f"Invalid live evidence: {exc}")
    version = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))["project"]["version"]
    print(json.dumps({"version": version, "release_gate": "blocked" if blockers else "pass",
                      "blockers": blockers}, indent=2))
    return 2 if blockers else 0


if __name__ == "__main__":
    sys.exit(main())
