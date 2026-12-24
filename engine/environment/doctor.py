"""Inspect local executables without installing or changing anything."""
import platform
import shutil
import subprocess
import sys
from .background import window_flags


def executable(name: str, args: tuple[str, ...] = ("--version",)) -> dict:
    path = shutil.which(name)
    if not path:
        return {"available": False, "detail": "not found on PATH"}
    try:
        result = subprocess.run([path, *args], capture_output=True, text=True,
                                timeout=15, check=False, creationflags=window_flags())
        lines = (result.stdout or result.stderr).splitlines()
        return {"available": result.returncode == 0,
                "detail": lines[0][:240] if lines else f"exit {result.returncode}"}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"available": False, "detail": str(exc)}


def inspect() -> dict:
    return {"system": platform.system(), "python": platform.python_version(),
            "python_required": "3.14", "python_supported": sys.version_info[:2] == (3, 14),
            "tools": {name: executable(name, ("-version",) if name in ("ffmpeg", "ffprobe") else ("--version",)) for name in
                      ("hermes", "node", "ffmpeg", "ffprobe", "hyperframes")},
            "notes": ["HyperFrames may also be available through a project-local Node installation.",
                      "Executable discovery does not verify a render or Hermes skill loading."]}
