"""Build portable source and invoke the repository-pinned HyperFrames CLI."""
from html import escape
import os
from pathlib import Path
import shutil
from string import Template
import subprocess

from engine.environment.background import window_flags
from engine.design.svg import scene_svg
from engine.motion.animation import animation_js
from engine.motion.timeline import timeline
from .audio import check_audio

ROOT = Path(__file__).resolve().parents[2]
RENDERER = ROOT / "renderers" / "hyperframes"
TEMPLATES = ROOT / "templates" / "hyperframes"
CACHE = ROOT / ".cache" / "hyperframes"


def build_source(script: dict, destination: Path, cues=None, audio: Path | None = None):
    if script["format"] != "video":
        raise ValueError("Expected video script")
    if (cues is None) != (audio is None):
        raise ValueError("Word cues and audio must be supplied together")
    if audio is not None and (not audio.is_file() or audio.suffix.lower() not in (".wav", ".mp3", ".m4a")):
        raise ValueError("Audio must be an existing WAV, MP3 or M4A file")
    segments = timeline(script["scenes"], cues)
    if audio is not None:
        check_audio(audio, segments)
    if abs(segments[-1].end - script["duration_seconds"]) > 0.001:
        raise ValueError("Duration must match final scene")
    pages = [scene_svg(s, i, len(segments), video=True) for i, s in enumerate(script["scenes"])]
    dependency = RENDERER / "node_modules"
    gsap = dependency / "gsap" / "dist" / "gsap.min.js"
    font_dir = dependency / "@fontsource" / "inter" / "files"
    fonts = [font_dir / f"inter-latin-{weight}-normal.woff2" for weight in (500, 600, 700)]
    if not gsap.is_file() or not all(font.is_file() for font in fonts):
        raise RuntimeError("Install renderer dependencies with npm ci in renderers/hyperframes")
    if destination.exists() and any(destination.iterdir()):
        raise FileExistsError("Source directory must be empty")
    assets = destination / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    shutil.copy2(gsap, assets / "gsap.min.js")
    for weight, font in zip((500, 600, 700), fonts):
        shutil.copy2(font, assets / f"inter-{weight}.woff2")
    shutil.copy2(dependency / "@fontsource" / "inter" / "LICENSE", assets / "inter-LICENSE.txt")
    shutil.copy2(TEMPLATES / "style.css", assets / "style.css")
    (assets / "timeline.js").write_text(animation_js(segments), encoding="utf-8")
    audio_tag = ""
    if audio is not None:
        name = "narration" + audio.suffix.lower()
        shutil.copy2(audio, assets / name)
        audio_tag = (f'<audio id="narration" data-start="0" data-duration="{segments[-1].end}" '
                     f'data-track-index="1" src="assets/{name}"></audio>')
    scenes = "\n".join(f'<section id="scene-{i}" class="scene">{page}</section>'
                       for i, page in enumerate(pages))
    template = Template((TEMPLATES / "index.html.tmpl").read_text("utf-8"))
    html = template.substitute(language=escape(script["language"], quote=True),
                               duration=segments[-1].end, scenes=scenes, audio=audio_tag)
    (destination / "index.html").write_text(html, encoding="utf-8")
    return destination / "index.html"


def cli_environment():
    env = os.environ.copy()
    CACHE.mkdir(parents=True, exist_ok=True, mode=0o700)
    env["HYPERFRAMES_CACHE_DIR"] = str(CACHE)
    env["HYPERFRAMES_NO_TELEMETRY"] = "1"
    return env


def run_cli(arguments: list[str]) -> int:
    node = shutil.which("node")
    cli = RENDERER / "node_modules" / "hyperframes" / "bin" / "hyperframes.mjs"
    if not node or not cli.is_file():
        raise RuntimeError("Node and npm ci renderer dependencies are required")
    return subprocess.run([node, str(cli), *arguments], env=cli_environment(), check=False, creationflags=window_flags()).returncode
