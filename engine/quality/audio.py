"""Measure audio level without claiming speech alignment."""
import re
from .probe import run_tool


def inspect_audio(video) -> dict:
    log = run_tool("ffmpeg", ["-hide_banner", "-nostats", "-i", str(video),
                              "-map", "0:a:0", "-af", "volumedetect",
                              "-f", "null", "-"], stderr=True).decode("utf-8", errors="replace")

    def level(name):
        match = re.search(rf"{name}:\s*(-?\d+(?:\.\d+)?) dB", log)
        if not match:
            raise ValueError(f"Could not measure {name}")
        return float(match.group(1))

    return {"mean_db": level("mean_volume"), "peak_db": level("max_volume")}
