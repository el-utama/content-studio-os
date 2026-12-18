"""Prepare and validate model-independent skill exchanges."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.portable.catalog import discover
from engine.portable.contracts import CONTRACTS, contract_for
from engine.portable.prompt import make_prompt
from engine.portable.references import read_references
from engine.portable.validation import parse_json, response_errors


def emit_json(data):
    print(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False))


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("catalog", help="List available skills and default contracts")
    sub.add_parser("tools", help="Print host tool definitions")
    for command in ("prepare", "validate", "extract"):
        item = sub.add_parser(command)
        item.add_argument("--skill", required=True)
        item.add_argument("--contract", choices=CONTRACTS)
        if command == "prepare":
            item.add_argument("--input", type=Path, required=True, help="Request JSON")
            item.add_argument("--reference", action="append", default=[], help="Repository-relative text file")
        else:
            item.add_argument("--response", type=Path, required=True)
            item.add_argument("--artifact-root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        if args.command == "catalog":
            emit_json([{"skill": name, "default_contract": contract_for(name),
                        "source": path.relative_to(ROOT).as_posix()}
                       for name, path in discover().items()])
            return 0
        if args.command == "tools":
            emit_json(parse_json((ROOT / "config/portable-tools.json").read_text("utf-8")))
            return 0
        if args.skill not in discover():
            raise ValueError(f"Unknown skill: {args.skill}")
        contract = contract_for(args.skill, args.contract)
        if args.command == "prepare":
            request = parse_json(args.input.read_text("utf-8"))
            refs = read_references(args.reference, ROOT)
            print(make_prompt(args.skill, contract, request, refs), end="")
            return 0
        response = parse_json(args.response.read_text("utf-8"))
        errors = response_errors(response, args.skill, contract, artifact_root=args.artifact_root)
        if args.command == "validate":
            emit_json({"valid": not errors, "errors": errors,
                       "status": response.get("status") if isinstance(response, dict) else None})
            return int(bool(errors))
        if errors:
            emit_json({"valid": False, "errors": errors})
            return 1
        if response["status"] == "blocked":
            emit_json({"status": "blocked", "blockers": response["blockers"]})
            return 2
        emit_json(response["payload"])
        return 0
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
