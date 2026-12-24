"""Summarize local prerequisites for the visual panel."""
from pathlib import Path
from engine.environment.doctor import executable


def summarize(report: dict, root: Path, hermes: str) -> list[dict]:
    tools = dict(report["tools"])
    tools["hermes"] = executable(hermes)
    tools["npm"] = executable("npm")
    local_cli = root / "renderers/hyperframes/node_modules/hyperframes/bin/hyperframes.mjs"
    if local_cli.is_file():
        tools["hyperframes"] = {"available": True, "detail": "Terpasang di proyek"}
    labels = {"hermes": "Hermes", "node": "Node.js", "npm": "npm",
              "ffmpeg": "FFmpeg", "ffprobe": "FFprobe", "hyperframes": "HyperFrames"}
    items = [{"name": "Python 3.14", "available": report["python_supported"],
              "detail": report["python"]}]
    items.extend({"name": label, **tools[name]} for name, label in labels.items())
    from .onboarding import version_info
    items.append(version_info(hermes))
    return items
