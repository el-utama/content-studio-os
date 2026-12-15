"""Checks that span fields and cannot be expressed by basic schema rules."""
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from .paths import resolve_artifact


def timestamp(value: str) -> bool:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None
    except ValueError:
        return False


def scene_errors(scene: dict) -> list[str]:
    errors = []
    for accent in scene["accents"]:
        if accent not in scene["headline"]:
            errors.append(f"{scene['id']}: accent not in headline: {accent}")
    return errors


def script_errors(script: dict) -> list[str]:
    errors = []
    scenes = script["scenes"]
    ids = [scene["id"] for scene in scenes]
    if len(ids) != len(set(ids)):
        errors.append("Scene IDs must be unique")
    if script["payoff_scene"] not in ids:
        errors.append("payoff_scene must reference an existing scene")
    for scene in scenes:
        errors.extend(scene_errors(scene))
    if script["format"] == "video":
        duration = script["duration_seconds"]
        if duration is None:
            errors.append("Video requires duration_seconds")
        previous = 0
        for scene in scenes:
            start, end = scene["start"], scene["end"]
            if start is None or end is None or end <= start:
                errors.append(f"{scene['id']}: invalid interval")
                continue
            if abs(start - previous) > 0.001:
                errors.append(f"{scene['id']}: timeline gap or overlap")
            previous = end
        if duration is not None and abs(previous - duration) > 0.001:
            errors.append("Final scene end must match duration_seconds")
    for claim in script["claim_evidence_map"]:
        if not claim["unverified"] and not claim["evidence_ids"]:
            errors.append("Verified claims require evidence IDs")
    return errors


def semantic_errors(kind: str, data: dict, root: Path) -> list[str]:
    if kind == "scene":
        return scene_errors(data)
    if kind == "script":
        return script_errors(data)
    if kind == "evidence":
        errors = []
        url = urlsplit(data["url"])
        if url.scheme not in ("https", "http") or not url.netloc:
            errors.append("Evidence URL must be an HTTP(S) URL")
        if not timestamp(data["checked_at"]):
            errors.append("checked_at must be an ISO timestamp with timezone")
        return errors
    if kind == "production":
        errors = []
        for field in ("source_path", "output_path"):
            if data[field] is not None:
                try:
                    resolve_artifact(root, data[field])
                except ValueError as exc:
                    errors.append(f"{field}: {exc}")
        return errors
    if kind == "audit":
        errors = []
        if not timestamp(data["checked_at"]):
            errors.append("checked_at must be an ISO timestamp with timezone")
        if data["status"] == "READY" and (
            data["unverified"] or any(x["severity"] == "blocker" for x in data["issues"])
        ):
            errors.append("READY cannot contain blockers or unverified checks")
        return errors
    return []
