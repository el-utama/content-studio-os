"""Portable media inspection using the installed FFmpeg tools."""
from fractions import Fraction
import json
import shutil
import subprocess


def run_tool(name: str, arguments: list[str], *, stderr=False) -> bytes:
    executable = shutil.which(name)
    if not executable:
        raise RuntimeError(f"{name} is required")
    result = subprocess.run([executable, *arguments], capture_output=True, timeout=120)
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace")[-1500:])
    return result.stderr if stderr else result.stdout


def inspect_video(path) -> dict:
    raw = run_tool("ffprobe", ["-v", "error", "-show_streams", "-show_format",
                               "-of", "json", str(path)])
    info = json.loads(raw)
    streams = info.get("streams", [])
    videos = [s for s in streams if s["codec_type"] == "video"
              and not s.get("disposition", {}).get("attached_pic")]
    if not videos:
        raise ValueError("No video stream")
    video = videos[0]
    try:
        fps = float(Fraction(video.get("avg_frame_rate", "0/1")))
    except (ValueError, ZeroDivisionError):
        fps = 0
    duration = float(video.get("duration") or info.get("format", {}).get("duration") or 0)
    return {"width": video["width"], "height": video["height"], "fps": fps,
            "duration": duration, "codec": video.get("codec_name"),
            "container": info.get("format", {}).get("format_name", ""),
            "audio_streams": sum(s["codec_type"] == "audio" for s in streams)}
