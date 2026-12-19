"""Check revision-bound reviews against the actual script and rendered video."""
from datetime import datetime
from pathlib import Path
import tempfile
from engine.quality.fingerprints import file_hash
from engine.quality.reviews import review_results, review_template
from engine.quality.visual_audit import measure
from engine.validation.validate import validate
from .artifacts import read_json


def timestamp(value: object) -> datetime:
    if not isinstance(value, str):
        raise ValueError("Timestamp must be a string")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Timestamp must include a timezone")
    return parsed


def reviewer_check(review: object, checked_at: str) -> dict:
    if not isinstance(review, dict) or not isinstance(review.get("reviewer"), str) or not review["reviewer"].strip():
        raise ValueError("Review needs a reviewer")
    if timestamp(review.get("reviewed_at")) < timestamp(checked_at):
        raise ValueError("Review predates the live check")
    return review


def check_hooks(artifact: Path, review_path: Path, checked_at: str) -> None:
    data = read_json(artifact)
    hooks = data.get("hooks") if isinstance(data, dict) else None
    if not isinstance(hooks, list) or len(hooks) != 5 or any(
            not isinstance(h, str) or not h.strip() for h in hooks):
        raise ValueError("Hook artifact must contain five nonblank hooks")
    if len({" ".join(h.casefold().split()) for h in hooks}) != 5:
        raise ValueError("Hook options must be distinct")
    review = reviewer_check(read_json(review_path), checked_at)
    if review.get("artifact_sha256") != file_hash(artifact):
        raise ValueError("Hook review does not match the artifact")
    if review.get("checks") != {"editorial": "pass", "distinct": "pass", "accuracy": "pass"}:
        raise ValueError("Hook review checks must all pass")


def check_video(script_path: Path, video: Path, review_path: Path, checked_at: str, root: Path) -> None:
    script = read_json(script_path)
    errors = validate("script", script, root)
    if errors or script.get("format") != "video":
        raise ValueError("Invalid video script")
    script_hash, video_hash = file_hash(script_path), file_hash(video)
    with tempfile.TemporaryDirectory(prefix="studio-release-audit-") as tmp:
        measurements = measure(script, video, Path(tmp))
    if any(issue["severity"] == "blocker" for issue in measurements["issues"]):
        raise ValueError("Rendered video failed automated audit")
    template = review_template(script, video_hash, script_hash,
                               bool(measurements["metadata"]["audio_streams"]))
    review = reviewer_check(read_json(review_path), checked_at)
    issues, pending = review_results(template, review)
    if issues or pending:
        raise ValueError("Video review contains failed or pending checks")
    if file_hash(script_path) != script_hash or file_hash(video) != video_hash:
        raise ValueError("Video or script changed during audit")
