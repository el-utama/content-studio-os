"""Prepare an explicit Canva handoff without calling external services."""
from pathlib import Path
from engine.design.carousel import export_carousel


def prepare_canva(scenes: list[dict], destination: Path, *, explicit_request: bool) -> dict:
    if not explicit_request:
        raise PermissionError("Canva requires an explicit user request")
    pages = export_carousel(scenes, destination)
    return {
        "backend": "canva",
        "status": "awaiting_authorized_connection",
        "pages": pages,
        "instructions": "Import the SVG pages using an authorized Canva connection. "
                        "Verify text and layout in Canva before export.",
    }
