"""Require explicit review of the exact rendered artifact."""
from .fingerprints import scene_hashes


def review_template(script, video_hash, script_hash, has_audio):
    global_checks = {"editorial": "pending"}
    if has_audio:
        global_checks["audio"] = "pending"
    return {"video_sha256": video_hash, "script_sha256": script_hash,
            "scene_hashes": scene_hashes(script), "global": global_checks,
            "scenes": {s["id"]: {"visual": "pending", "text": "pending", "timing": "pending"}
                       for s in script["scenes"]}}


def review_results(template, review):
    if review is None:
        review = template
    if not isinstance(review, dict) or not isinstance(review.get("global"), dict) or not isinstance(review.get("scenes"), dict):
        raise ValueError("Review must contain global and scene checks")
    if any(not isinstance(value, dict) for value in review["scenes"].values()):
        raise ValueError("Scene review checks must be objects")
    for field in ("video_sha256", "script_sha256", "scene_hashes"):
        if review.get(field) != template[field]:
            raise ValueError(f"Review is stale or mismatched: {field}")
    if set(review.get("scenes", {})) != set(template["scenes"]):
        raise ValueError("Review scene IDs do not match")
    issues, pending = [], []

    def check(actual, expected, scene_id, prefix):
        if set(actual) != set(expected):
            raise ValueError(f"Review checks do not match: {prefix}")
        for key, value in actual.items():
            if value not in ("pass", "fail", "pending"):
                raise ValueError(f"Invalid review result: {prefix}.{key}")
            if value == "pending":
                pending.append(f"{prefix}.{key}")
            elif value == "fail":
                issues.append({"scene_id": scene_id, "owner": "publishing-readiness",
                               "severity": "blocker", "fix": f"Revise {prefix}.{key} and review again."})

    check(review["global"], template["global"], None, "global")
    for key in template["scenes"]:
        check(review["scenes"][key], template["scenes"][key], key, key)
    return issues, pending
