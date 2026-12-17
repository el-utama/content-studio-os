"""Bound retries and determine which reviews must be repeated."""
MAX_ATTEMPTS = 2


def review_changes(previous: dict, current: dict) -> dict:
    old, new = previous["scene_hashes"], current["scene_hashes"]
    changed = sorted(key for key in old.keys() | new.keys() if old.get(key) != new.get(key))
    video_changed = previous["video_sha256"] != current["video_sha256"]
    script_changed = previous["script_sha256"] != current["script_sha256"]
    # A different render invalidates all frame-level review, even for unchanged copy.
    recheck = sorted(new) if video_changed else [key for key in changed if key in new]
    return {"changed_scenes": changed, "video_changed": video_changed,
            "script_changed": script_changed, "recheck_scenes": recheck,
            "recheck_editorial": script_changed or video_changed,
            "recheck_audio": video_changed or script_changed}


def next_attempt(history: list, issue: str) -> int | None:
    count = sum(entry["issue"] == issue for entry in history)
    return count + 1 if count < MAX_ATTEMPTS else None


def record_attempt(history: list, issue: str, result: str) -> list:
    attempt = next_attempt(history, issue)
    if attempt is None:
        raise ValueError(f"Retry limit reached for {issue}")
    return [*history, {"issue": issue, "attempt": attempt, "result": result}]


def carry_review(previous_template: dict, previous_review: dict, current_template: dict) -> dict:
    """Carry only checks whose exact render and scene inputs remain unchanged."""
    from copy import deepcopy
    from .reviews import review_results

    review_results(previous_template, previous_review)
    result = deepcopy(current_template)
    if previous_template["video_sha256"] != current_template["video_sha256"]:
        return result
    for key, digest in current_template["scene_hashes"].items():
        if previous_template["scene_hashes"].get(key) == digest:
            result["scenes"][key] = deepcopy(previous_review["scenes"][key])
    if previous_template["script_sha256"] == current_template["script_sha256"]:
        result["global"] = deepcopy(previous_review["global"])
    return result
