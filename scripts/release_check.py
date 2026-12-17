"""Check the V1 release gate without publishing or tagging."""
import json
from pathlib import Path
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.release.gate import live_evidence_errors, task_gate


def main():
    require_python()
    tasks = json.loads((ROOT / "docs/tracking/tasks.json").read_text("utf-8"))["tasks"]
    blockers = task_gate(tasks, ROOT)
    evidence = ROOT / "docs/evidence/m5-live.json"
    data = json.loads(evidence.read_text("utf-8")) if evidence.exists() else None
    blockers.extend(live_evidence_errors(data))
    version = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))["project"]["version"]
    print(json.dumps({"version": version, "release_gate": "blocked" if blockers else "pass",
                      "blockers": blockers}, indent=2))
    return 2 if blockers else 0


if __name__ == "__main__":
    sys.exit(main())
