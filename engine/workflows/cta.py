"""Validate explicit CTA prerequisites in a structured handoff."""


def cta_errors(cta: dict, available: set[str]) -> list[str]:
    errors = []
    if not cta.get("text") or not cta.get("action"):
        errors.append("CTA requires text and action")
    missing = set(cta.get("prerequisites", [])) - available
    if missing:
        errors.append("Unavailable CTA prerequisites: " + ", ".join(sorted(missing)))
    return errors
