"""Validate structured idea handoffs before writing."""
import re


def idea_errors(ideas: list[dict], evidence_ids: set[str]) -> list[str]:
    errors, seen_ids, seen_angles = [], set(), set()
    for idea in ideas:
        key = idea.get("content_id")
        if not key or key in seen_ids:
            errors.append("Missing or duplicate content_id")
        seen_ids.add(key)
        for field in ("audience", "angle", "core_message", "payoff", "objective"):
            if not idea.get(field):
                errors.append(f"{key}: missing {field}")
        angle = " ".join(re.findall(r"\w+", idea.get("angle", "").casefold()))
        if angle and angle in seen_angles:
            errors.append(f"{key}: duplicate angle")
        seen_angles.add(angle)
        for ref in idea.get("evidence_ids", []):
            if ref not in evidence_ids:
                errors.append(f"{key}: unknown evidence {ref}")
        if not idea.get("evidence_ids") and not idea.get("hypothesis"):
            errors.append(f"{key}: label evidence-free ideas as hypotheses")
    return errors
