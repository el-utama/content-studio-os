"""Show setup guidance or explicitly create a local virtual environment."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.setup import prepare
from engine.environment.runtime import require_python


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--create-venv", action="store_true")
    parser.add_argument("--install", action="store_true",
                        help="Install pinned dependencies into the local venv")
    args = parser.parse_args()
    try:
        prepare(ROOT, args.create_venv, args.install)
    except ValueError as exc:
        parser.error(str(exc))
    print("For an isolated Hermes home, run:")
    print("  python scripts/hermes_local.py init")
    print("  python scripts/hermes_local.py check")
    print("No Hermes configuration was modified.")


if __name__ == "__main__":
    main()
