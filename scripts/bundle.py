"""Build, verify or unpack a portable source bundle."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.deploy.bundle import build
from engine.deploy.verify import unpack, verified_contents


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build").add_argument("output", type=Path)
    for command in ("verify", "unpack"):
        child = sub.add_parser(command)
        child.add_argument("bundle", type=Path)
        child.add_argument("--sha256", help="Expected SHA-256 from a trusted source")
        if command == "unpack":
            child.add_argument("target", type=Path, help="New directory")
    args = parser.parse_args()
    try:
        if args.command == "build":
            result = build(ROOT, args.output)
        elif args.command == "verify":
            manifest, _ = verified_contents(args.bundle, args.sha256)
            result = {k: manifest[k] for k in ("version", "commit")}
            result["files"] = len(manifest["files"])
        else:
            manifest = unpack(args.bundle, args.target, args.sha256)
            result = {k: manifest[k] for k in ("version", "commit")}
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        print(f"Bundle operation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
