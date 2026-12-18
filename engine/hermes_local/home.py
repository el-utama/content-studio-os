"""Manage only the dedicated, ignored Hermes home for this repository."""
import json
import os
from pathlib import Path

MARKER = ".content-studio-home"
IDENTITY = "content-studio-os:hermes-home:1"


def home_path(root: Path) -> Path:
    home = root.resolve() / ".hermes-runtime"
    if home.is_symlink() or home.is_junction():
        raise ValueError("Hermes home must not be a symlink")
    return home


def verify_home(root: Path) -> Path:
    home = home_path(root)
    marker = home / MARKER
    if not home.is_dir() or not marker.is_file() or not (home / "config.yaml").is_file():
        raise ValueError("Dedicated home is not initialized. Run init first.")
    for directory, dirs, files in os.walk(home, followlinks=False):
        for name in dirs + files:
            path = Path(directory) / name
            if path.is_symlink() or path.is_junction():
                raise ValueError("Symlinks are not allowed inside the dedicated home")
    if marker.read_text("utf-8").strip() != IDENTITY:
        raise ValueError("Unrecognized Hermes home marker")
    return home


def verify_gateway_home(root: Path, home: Path) -> None:
    if (root / ".env").exists():
        raise ValueError("Move repo-root .env out of the way before starting the gateway")
    profiles = home / "profiles"
    if (profiles.exists() and any(profiles.iterdir())) or (home / "active_profile").exists():
        raise ValueError("Dedicated gateway home must not contain additional profiles")


def initialize_home(root: Path) -> Path:
    home = home_path(root)
    if home.exists():
        # Never adopt or overwrite an existing unrelated directory.
        return verify_home(root)
    home.mkdir(mode=0o700)
    for name, content in (
        (MARKER, IDENTITY + "\n"),
        ("config.yaml", json.dumps({"skills": {"external_dirs": ["../skills"]}}, indent=2) + "\n"),
    ):
        fd = os.open(home / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(content)
    return home
