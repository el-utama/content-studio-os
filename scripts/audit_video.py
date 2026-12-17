"""Audit a rendered MP4 and prepare a revision-bound manual review."""
import argparse
import json
from pathlib import Path
import sys
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.environment.runtime import require_python
from engine.quality.fingerprints import file_hash
from engine.quality.report import audit_report
from engine.quality.reviews import review_results, review_template
from engine.quality.visual_audit import measure
from engine.validation.validate import validate


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path, help="New or empty output directory")
    parser.add_argument("--review", type=Path, help="Completed review for these exact inputs")
    args = parser.parse_args()
    try:
        script = json.loads(args.script.read_text("utf-8"))
        errors = validate("script", script, Path.cwd())
        if errors or script.get("format") != "video":
            raise ValueError(errors or "Expected a video script")
        if args.output.exists() and any(args.output.iterdir()):
            raise FileExistsError("Audit output directory must be empty")
        video_hash, script_hash = file_hash(args.video), file_hash(args.script)
        args.output.mkdir(parents=True, exist_ok=True)
        measurements = measure(script, args.video, args.output)
        if file_hash(args.video) != video_hash or file_hash(args.script) != script_hash:
            raise ValueError("Inputs changed during audit")
        template = review_template(script, video_hash, script_hash,
                                   bool(measurements["metadata"]["audio_streams"]))
        review = json.loads(args.review.read_text("utf-8")) if args.review else None
        issues, pending = review_results(template, review)
        report = audit_report(script, measurements, issues, pending)
        errors = validate("audit", report, Path.cwd())
        if errors:
            raise ValueError(errors)
        write_json(args.output / "measurements.json", measurements)
        write_json(args.output / "review-template.json", template)
        write_json(args.output / "audit.json", report)
        print(json.dumps({"status": report["status"], "output": str(args.output)}))
        return 0 if report["status"] == "READY" else 2
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
