"""Create schema-compatible audit results from measurements and reviews."""
from datetime import datetime, timezone


def audit_report(script, measurements, review_issues, pending):
    issues = measurements["issues"] + review_issues
    if any(x["severity"] == "blocker" for x in measurements["issues"]):
        status = "BLOCKED"
    elif review_issues:
        status = "NEEDS_REVISION"
    elif pending:
        status = "DRAFT"
    else:
        status = "READY"
    return {"schema_version": "1.0", "project_id": script["project_id"],
            "revision": 1, "artifact_revision": script["revision"],
            "scope": ["video-metadata", "sampled-frames", "editorial", "visual", "text",
                      "timing"] + (["audio"] if measurements["metadata"]["audio_streams"] else []),
            "status": status, "issues": issues, "unverified": pending,
            "checked_at": datetime.now(timezone.utc).isoformat()}
