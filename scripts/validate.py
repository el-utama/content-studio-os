"""Validate one JSON artifact using the bundled schemas."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.environment.runtime import require_python


def reject_constant(value):
    raise ValueError(f"Non-finite JSON number: {value}")


def main():
    require_python()
    from engine.validation.schema import KINDS
    from engine.validation.validate import validate
    from engine.validation.references import evidence_reference_errors
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=KINDS)
    parser.add_argument("file", type=Path)
    parser.add_argument("--root", type=Path, default=Path.cwd(),
                        help="Project root for artifact path checks")
    parser.add_argument("--evidence", type=Path, action="append", default=[],
                        help="Evidence JSON file; repeat to check script references")
    args = parser.parse_args()
    try:
        data = json.loads(args.file.read_text("utf-8"), parse_constant=reject_constant)
        errors = validate(args.kind, data, args.root)
        if args.evidence and args.kind != "script":
            errors.append("--evidence applies only to script")
        if args.evidence and not errors:
            items = []
            for path in args.evidence:
                item = json.loads(path.read_text("utf-8"), parse_constant=reject_constant)
                problems = validate("evidence", item, args.root)
                errors.extend(f"{path.name}: {problem}" for problem in problems)
                if not problems:
                    items.append(item)
            if not errors:
                errors.extend(evidence_reference_errors(data, items))
    except (OSError, ValueError) as exc:
        errors = [str(exc)]
    print(json.dumps({"valid": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
