"""Evaluate release prerequisites without publishing."""
from datetime import datetime
import re

SHA256 = re.compile(r"^[0-9a-f]{64}$")


def live_evidence_errors(data) -> list[str]:
    if not isinstance(data, dict):
        return ["Live model evidence is missing"]
    errors = []
    for field in ("hermes_version", "provider", "model", "checked_at"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            errors.append(f"Missing {field}")
    try:
        if datetime.fromisoformat(data.get("checked_at", "").replace("Z", "+00:00")).tzinfo is None:
            errors.append("checked_at needs a timezone")
    except (ValueError, TypeError, AttributeError):
        errors.append("Invalid checked_at")
    for name in ("hook", "video"):
        result = data.get(name, {})
        if not isinstance(result, dict) or result.get("status") != "pass":
            errors.append(f"{name} has not passed")
            continue
        hashes = result.get("artifact_sha256", [])
        if not isinstance(hashes, list) or not hashes or any(
                not isinstance(x, str) or not SHA256.fullmatch(x) for x in hashes):
            errors.append(f"{name} needs artifact hashes")
    return errors


def task_gate(tasks, root) -> list[str]:
    by_id = {task["id"]: task for task in tasks}
    blockers = []
    for key in ("M5-01", "M5-02"):
        task = by_id.get(key)
        if not task or task["status"] != "done":
            blockers.append(f"{key} is not done")
        elif any(by_id.get(dep, {}).get("status") != "done" for dep in task["depends_on"]):
            blockers.append(f"{key} has incomplete dependencies")
        elif not task["evidence"] or any(not (root / path).exists() for path in task["evidence"]):
            blockers.append(f"{key} lacks evidence")
    return blockers
