"""Check narration duration before claiming cue alignment is usable."""
import json
from pathlib import Path
import shutil
import subprocess


def check_audio(path: Path, segments: list) -> None:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe is required when using audio cues")
    raw = subprocess.check_output([ffprobe, "-v", "error", "-show_streams",
                                   "-show_format", "-of", "json", str(path)])
    info = json.loads(raw)
    if not any(s["codec_type"] == "audio" for s in info["streams"]):
        raise ValueError("File has no audio stream")
    duration = float(info["format"]["duration"])
    last_cue = max((s.start + end for s in segments for _, end in s.cues), default=0)
    if duration + 0.05 < last_cue or duration > segments[-1].end + 0.05:
        raise ValueError("Audio duration does not cover cues or exceeds the video")
