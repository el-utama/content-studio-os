"""Verify project skill content through Hermes' skill_view in its Python environment."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python

EXPECTED = {
    "content-director": "skills/orchestration/content-director/SKILL.md",
    "hook-lab": "skills/strategy/hook-lab/SKILL.md",
}


def main():
    require_python()
    try:
        from tools.skills_tool import skill_view
    except ImportError:
        print(json.dumps({"status": "blocked", "reason": "Run with the Hermes Python environment"}))
        return 2
    results = {}
    for name, relative in EXPECTED.items():
        try:
            result = json.loads(skill_view(name, preprocess=False))
            expected = (ROOT / relative).read_text("utf-8").strip()
            results[name] = bool(result.get("success") and expected in result.get("content", ""))
        except (ValueError, OSError, TypeError):
            results[name] = False
    ok = all(results.values())
    print(json.dumps({"status": "pass" if ok else "blocked", "content_matches": results}, indent=2))
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
