"""Print a workflow plan; Hermes executes the selected skills."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.environment.runtime import require_python
from engine.workflows.router import MODES, RouteRequest, route


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES)
    parser.add_argument("--research", action="store_true")
    parser.add_argument("--intent", choices=("hook", "script", "cta", "edit"), default="hook")
    parser.add_argument("--deliverable", choices=("text", "carousel", "video", "canva"),
                        default="text")
    parser.add_argument("--explicit-canva", action="store_true")
    args = parser.parse_args()
    try:
        result = route(RouteRequest(args.mode, args.research, args.deliverable, args.explicit_canva, args.intent))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
