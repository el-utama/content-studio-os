"""Invoke the private model worker using the project Python environment."""
import json
import os
from pathlib import Path
import subprocess


def worker(root: Path, action: str, values=None):
    if action not in ("read", "apply", "restore"):
        raise ValueError("Tindakan model tidak dikenal.")
    python = root / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.is_file():
        raise ValueError("Siapkan Studio terlebih dahulu.")
    result = subprocess.run([str(python), str(root / "scripts/studio_models.py"), action],
                            cwd=root, input=json.dumps(values or {}), capture_output=True,
                            text=True, encoding="utf-8", timeout=30,
                            creationflags=(subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0))
    try:
        response = json.loads(result.stdout)
    except ValueError:
        raise ValueError("Pemeriksaan konfigurasi gagal. Periksa setup Studio.") from None
    if result.returncode or not response.get("ok"):
        raise ValueError(response.get("error", "Konfigurasi gagal diproses."))
    return response["models"]
