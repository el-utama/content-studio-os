"""Run a disposable real Hermes gateway without bot tokens or provider calls."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.hermes_local.gateway_smoke import smoke


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hermes-python", required=True, type=Path,
                        help="Python executable in the Hermes test environment")
    args = parser.parse_args()
    try:
        print(json.dumps(smoke(args.hermes_python), indent=2))
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
