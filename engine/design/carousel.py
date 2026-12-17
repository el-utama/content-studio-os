"""Export editable SVG pages and a portable index."""
from html import escape
import json
from pathlib import Path
from .svg import scene_svg


def export_carousel(scenes: list[dict], destination: Path) -> list[str]:
    if not scenes:
        raise ValueError("Carousel requires at least one page")
    if destination.exists() and any(destination.iterdir()):
        raise FileExistsError("Destination must be empty")
    pages = [scene_svg(scene, i, len(scenes)) for i, scene in enumerate(scenes)]
    destination.mkdir(parents=True, exist_ok=True)
    names = []
    for i, page in enumerate(pages, 1):
        name = f"page-{i:02}.svg"
        (destination / name).write_text(page, encoding="utf-8")
        names.append(name)
    (destination / "manifest.json").write_text(json.dumps(
        {"width": 1080, "height": 1350, "pages": names}, indent=2), encoding="utf-8")
    figures = "".join(f'<img src="{escape(name)}" alt="Page {i}">'
                      for i, name in enumerate(names, 1))
    (destination / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Carousel preview</title>'
        '<style>body{background:#777;display:flex;flex-wrap:wrap;gap:16px}'
        'img{width:min(320px,90vw);height:auto}</style>' + figures, encoding="utf-8")
    return names
