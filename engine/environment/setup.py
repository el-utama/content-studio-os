"""Portable setup helpers. Installation is opt-in."""
import os
import subprocess
import venv
from pathlib import Path
from .background import window_flags


def prepare(root: Path, create: bool, install: bool) -> None:
    if install and not create:
        raise ValueError("--install requires --create-venv")
    if not create:
        return
    env = root / ".venv"
    if not env.exists():
        venv.EnvBuilder(with_pip=True, symlinks=os.name != "nt").create(env)
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if install:
        subprocess.run([str(python), "-m", "pip", "install", "-r",
                        str(root / "requirements.lock")], check=True, creationflags=window_flags())
