"""Repair only mechanical delivery-profile mismatches."""
from pathlib import Path
import shutil
import subprocess


def needs_normalization(metadata: dict) -> bool:
    return ((metadata["width"], metadata["height"]) != (1080, 1920)
            or metadata["codec"] != "h264" or "mp4" not in metadata["container"])


def normalize_video(source: Path, destination: Path) -> None:
    if destination.exists():
        raise FileExistsError(destination)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required")
    # Preserve the full image with letterboxing when aspect ratios differ.
    filters = ("scale=1080:1920:force_original_aspect_ratio=decrease:"
               "force_divisible_by=2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1")
    result = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-n",
                             "-i", str(source), "-map", "0:v:0", "-map", "0:a?",
                             "-vf", filters, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                             "-preset", "fast", "-crf", "20", "-c:a", "aac",
                             "-movflags", "+faststart", str(destination)],
                            capture_output=True, timeout=1800)
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace")[-1500:])
