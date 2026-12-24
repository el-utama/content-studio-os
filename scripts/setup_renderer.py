"""Install pinned renderer dependencies and optionally download Chrome locally."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.environment.runtime import require_python
from engine.environment.background import window_flags
from engine.production.hyperframes import RENDERER, run_cli


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", action="store_true", help="Download the render browser into repo cache")
    args = parser.parse_args()
    npm = shutil.which("npm")
    if not npm or not shutil.which("node"):
        print("Node >=22.19 and npm are required", file=sys.stderr)
        return 1
    result = subprocess.run([npm, "ci", "--no-audit", "--no-fund"], cwd=RENDERER, creationflags=window_flags())
    if result.returncode:
        return result.returncode
    return run_cli(["browser", "ensure"]) if args.browser else 0


if __name__ == "__main__":
    sys.exit(main())
