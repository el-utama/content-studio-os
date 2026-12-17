"""Extract review images and measure simple frame signals."""
from math import sqrt
from .probe import run_tool


def frame_arguments(video, seconds):
    return ["-hide_banner", "-loglevel", "error", "-ss", f"{seconds:.3f}",
            "-i", str(video), "-frames:v", "1"]


def frame_signal(video, seconds) -> dict:
    raw = run_tool("ffmpeg", [*frame_arguments(video, seconds), "-vf",
                             "scale=64:64,format=gray", "-f", "rawvideo", "pipe:1"])
    if len(raw) != 4096:
        raise ValueError(f"No decoded frame at {seconds:.3f}s")
    mean = sum(raw) / len(raw)
    deviation = sqrt(sum((v - mean) ** 2 for v in raw) / len(raw))
    return {"mean": round(mean, 2), "stddev": round(deviation, 2),
            "near_black": mean < 8, "near_uniform": deviation < 2}


def save_frame(video, seconds, destination):
    run_tool("ffmpeg", [*frame_arguments(video, seconds), "-threads", "1",
                        "-y", str(destination)])
