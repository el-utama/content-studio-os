"""Validate scene timing and optional audio-derived word cues."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Segment:
    index: int
    start: float
    end: float
    cues: tuple[tuple[float, float], ...] = ()


def timeline(scenes: list[dict], cues: dict | None = None) -> list[Segment]:
    if not scenes:
        raise ValueError("Timeline requires scenes")
    if cues is not None and set(cues) != {s["id"] for s in scenes}:
        raise ValueError("Cue IDs must match scene IDs")
    result, previous = [], 0.0
    for index, scene in enumerate(scenes):
        start, end = scene["start"], scene["end"]
        if (start is None or end is None or not math.isfinite(start)
                or not math.isfinite(end) or abs(start - previous) > 0.001 or end - start < 2):
            raise ValueError(f"{scene['id']}: invalid or shorter than two-second interval")
        intervals = []
        if cues is not None:
            entries = cues[scene["id"]]
            if [c["word"] for c in entries] != scene["headline"].split():
                raise ValueError(f"{scene['id']}: cue words must match headline")
            last = 0.0
            for cue in entries:
                a, b = cue["start"], cue["end"]
                if not (math.isfinite(a) and math.isfinite(b)
                        and last <= a < b <= end - start):
                    raise ValueError(f"{scene['id']}: invalid cue interval")
                intervals.append((a, b))
                last = b
        result.append(Segment(index, start, end, tuple(intervals)))
        previous = end
    return result
