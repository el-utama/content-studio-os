"""Audit and repair mechanical delivery problems without overwriting inputs."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.quality.normalize import needs_normalization, normalize_video
from engine.quality.revision import next_attempt, record_attempt, review_changes
from engine.state.store import atomic_write


def read(path):
    return json.loads(path.read_text("utf-8"))


def audit(script, video, output, review=None):
    command = [sys.executable, str(ROOT / "scripts/audit_video.py"),
               str(script), str(video), str(output)]
    if review:
        command.extend(["--review", str(review)])
    result = subprocess.run(command, check=False)
    if result.returncode not in (0, 2) or not (output / "audit.json").exists():
        raise RuntimeError("Audit failed; inspect the preceding error")
    return read(output / "audit.json"), read(output / "measurements.json")


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path, help="New or empty run directory")
    parser.add_argument("--review", type=Path)
    args = parser.parse_args()
    try:
        if args.output.exists() and any(args.output.iterdir()):
            raise FileExistsError("Run directory must be empty")
        args.output.mkdir(parents=True, exist_ok=True)
        script, video = args.script.resolve(), args.video.resolve()
        history = []
        ledger = args.output / "attempts.json"
        atomic_write(ledger, {"attempts": history})
        audit_dir = args.output / "audit-0"
        report, measurements = audit(script, video, audit_dir, args.review)
        while report["status"] == "BLOCKED" and needs_normalization(measurements["metadata"]):
            attempt = next_attempt(history, "delivery-profile")
            if attempt is None:
                break
            candidate = args.output / f"candidate-{attempt}"
            candidate.mkdir()
            target = candidate / "video.mp4"
            # Persist the attempt before executing the encoder.
            history = record_attempt(history, "delivery-profile", "started")
            atomic_write(ledger, {"attempts": history})
            normalize_video(video, target)
            shutil.copy2(script, candidate / "script.json")
            script, video = candidate / "script.json", target
            next_dir = args.output / f"audit-{attempt}"
            report, measurements = audit(script, video, next_dir)
            changes = review_changes(read(audit_dir / "review-template.json"),
                                     read(next_dir / "review-template.json"))
            atomic_write(candidate / "review-changes.json", changes)
            history[-1]["result"] = report["status"]
            atomic_write(ledger, {"attempts": history})
            audit_dir = next_dir
        print(json.dumps({"status": report["status"], "audit": str(audit_dir),
                          "attempts": len(history)}))
        return 0 if report["status"] == "READY" else 2
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
