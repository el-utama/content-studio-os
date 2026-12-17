"""Check whether the installed Hermes CLI lists the project skills."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = tuple(p.parent.name for p in (ROOT / "skills").rglob("SKILL.md"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=int, default=30)
    args = parser.parse_args()
    executable = shutil.which("hermes")
    if not executable:
        print(json.dumps({"status": "blocked", "reason": "Hermes executable not found"}))
        return 2
    try:
        result = subprocess.run([executable, "skills", "list"], capture_output=True,
                                text=True, timeout=args.timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}))
        return 2
    missing = [name for name in EXPECTED if name not in result.stdout]
    ok = result.returncode == 0 and not missing
    print(json.dumps({"status": "pass" if ok else "blocked", "missing": missing,
                      "exit_code": result.returncode,
                      "note": "Names alone do not prove which copy was loaded."}, indent=2))
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
