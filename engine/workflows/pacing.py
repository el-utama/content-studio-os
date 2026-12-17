"""Estimate narration pace without asserting actual audio synchronization."""
import re


def word_count(text: str) -> int:
    return len(re.findall(r"\b[\w]+(?:['’\-][\w]+)*\b", text, flags=re.UNICODE))


def narration_pace(text: str, seconds: float, limit: float = 155) -> dict:
    if seconds <= 0 or limit <= 0:
        raise ValueError("Duration and pace limit must be positive")
    count = word_count(text)
    wpm = round(count * 60 / seconds, 1)
    return {"words": count, "estimated_wpm": wpm, "needs_review": wpm > limit}
