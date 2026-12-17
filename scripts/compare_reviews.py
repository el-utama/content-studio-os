"""Compare audit review templates and list checks that need repeating."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.environment.runtime import require_python
from engine.quality.revision import carry_review, review_changes


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument("--review", type=Path, help="Completed previous review")
    parser.add_argument("--output", type=Path, help="New review file with eligible checks carried")
    args = parser.parse_args()
    previous = json.loads(args.previous.read_text("utf-8"))
    current = json.loads(args.current.read_text("utf-8"))
    if bool(args.review) != bool(args.output):
        parser.error("--review and --output must be supplied together")
    if args.review:
        result = carry_review(previous, json.loads(args.review.read_text("utf-8")), current)
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
    print(json.dumps(review_changes(previous, current), indent=2))


if __name__ == "__main__":
    main()
