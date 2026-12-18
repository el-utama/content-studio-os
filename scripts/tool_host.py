"""Expose allowlisted local tools to an agent host."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.environment.runtime import require_python
from engine.portable.tools import call_tool, model_definitions
from engine.portable.validation import parse_json


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("definitions")
    call = sub.add_parser("call")
    call.add_argument("--allow-write", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "definitions":
            result = model_definitions()
        else:
            request = parse_json(sys.stdin.read())
            if not isinstance(request, dict) or set(request) != {"name", "arguments"}:
                raise ValueError("Expected name and arguments")
            if not isinstance(request["name"], str):
                raise ValueError("Tool name must be a string")
            result = call_tool(request["name"], request["arguments"], args.allow_write)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return int(isinstance(result, dict) and result.get("exit_code", 0) != 0)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
