"""Allocate draft ideas to dates within a stated daily capacity."""
from datetime import date, timedelta


def allocate(ideas: list[dict], start: date, days: int, capacity: int) -> dict:
    if days < 1 or capacity < 1:
        raise ValueError("Days and daily capacity must be positive")
    ids = [idea["content_id"] for idea in ideas]
    if len(set(ids)) != len(ids):
        raise ValueError("Content IDs must be unique")
    slots, remaining = [], []
    for index, idea in enumerate(ideas):
        day = index // capacity
        if day >= days:
            remaining.append(idea)
        else:
            slots.append({**idea, "date": (start + timedelta(days=day)).isoformat(),
                          "status": "draft"})
    return {"calendar": slots, "unscheduled": remaining}
