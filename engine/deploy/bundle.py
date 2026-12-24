"""Build deterministic source bundles from a committed Git tree."""
import hashlib
import json
from pathlib import Path
import re
import tomllib
import zipfile
from .source import committed_files

MANIFEST = "bundle-manifest.json"
REQUIRED = {"Content Studio.pyw", "scripts/studio_panel.py", "scripts/windows_launcher.py", "scripts/package_windows.py", "engine/studio/web/index.html",
            "engine/studio/web/panel.css", "engine/studio/web/panel.js", "pyproject.toml", "requirements.lock", "scripts/setup.py", "scripts/hermes_local.py", "scripts/studio.py",
            "renderers/hyperframes/package-lock.json", "skills/orchestration/content-director/SKILL.md"}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def bundle_name(version: str) -> str:
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+(?:rc\d+)?", version):
        raise ValueError("Unsupported project version")
    return f"content-studio-os-{version}"


def write_entry(archive, name, data):
    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.create_system = 3
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    archive.writestr(info, data)


def build(root: Path, output: Path) -> dict:
    commit, files = committed_files(root)
    if not REQUIRED.issubset(files) or MANIFEST in files:
        raise ValueError("Missing required files or reserved manifest path")
    version = tomllib.loads(files["pyproject.toml"].decode())["project"]["version"]
    prefix = bundle_name(version)
    manifest = {"schema_version": 1, "version": version, "commit": commit,
                "files": {name: digest(data) for name, data in sorted(files.items())}}
    payload = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    output.parent.mkdir(parents=True, exist_ok=True)
    # Refuse to replace an existing artifact.
    with output.open("xb") as stream, zipfile.ZipFile(stream, "w") as archive:
        for name, data in sorted(files.items()):
            write_entry(archive, f"{prefix}/{name}", data)
        write_entry(archive, f"{prefix}/{MANIFEST}", payload)
    return {"version": version, "commit": commit, "files": len(files),
            "sha256": digest(output.read_bytes())}
