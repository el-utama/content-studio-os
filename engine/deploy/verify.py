"""Verify every member before extracting a source bundle."""
import json
from pathlib import Path
import re
import shutil
import stat
import zipfile
from .bundle import MANIFEST, REQUIRED, bundle_name, digest
from .source import safe_path

MAX_BYTES = 64 * 1024 * 1024
MAX_FILES = 10000


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate manifest key")
        result[key] = value
    return result


def verified_contents(bundle: Path, expected_sha256: str | None = None) -> tuple[dict, dict]:
    if bundle.stat().st_size > MAX_BYTES:
        raise ValueError("Bundle exceeds size limits")
    if expected_sha256 is not None:
        if not re.fullmatch(r"[0-9a-f]{64}", expected_sha256) or digest(bundle.read_bytes()) != expected_sha256:
            raise ValueError("Bundle SHA-256 mismatch")
    with zipfile.ZipFile(bundle) as archive:
        entries = archive.infolist()
        if len(entries) > MAX_FILES or sum(e.file_size for e in entries) > MAX_BYTES:
            raise ValueError("Bundle exceeds size limits")
        names = [e.filename for e in entries]
        if len({name.casefold() for name in names}) != len(names):
            raise ValueError("Duplicate bundle paths")
        if any(e.is_dir() or stat.S_ISLNK(e.external_attr >> 16) for e in entries):
            raise ValueError("Directories and symlinks are not allowed")
        manifests = [name for name in names if name.endswith("/" + MANIFEST)]
        if len(manifests) != 1:
            raise ValueError("Expected one bundle manifest")
        manifest = json.loads(archive.read(manifests[0]), object_pairs_hook=unique_object)
        if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
            raise ValueError("Unsupported bundle manifest")
        if not isinstance(manifest.get("commit"), str) or not re.fullmatch(r"[0-9a-f]{40}", manifest["commit"]):
            raise ValueError("Invalid commit identifier")
        prefix = bundle_name(manifest.get("version"))
        if manifests[0] != f"{prefix}/{MANIFEST}":
            raise ValueError("Invalid manifest location")
        hashes = manifest.get("files")
        if not isinstance(hashes, dict) or not REQUIRED.issubset(hashes):
            raise ValueError("Missing required bundle files")
        if any(not isinstance(n, str) or not safe_path(n) or
               not isinstance(h, str) or not re.fullmatch(r"[0-9a-f]{64}", h)
               for n, h in hashes.items()):
            raise ValueError("Invalid manifest file reference")
        if set(names) != {f"{prefix}/{name}" for name in hashes} | {manifests[0]}:
            raise ValueError("Bundle entries differ from manifest")
        files = {}
        for name, expected in hashes.items():
            data = archive.read(f"{prefix}/{name}")
            if digest(data) != expected:
                raise ValueError(f"File hash mismatch: {name}")
            files[name] = data
        return manifest, files


def unpack(bundle: Path, target: Path, expected_sha256: str | None = None) -> dict:
    manifest, files = verified_contents(bundle, expected_sha256)
    # Exclusive creation prevents overwriting an existing installation.
    target.mkdir(parents=True, exist_ok=False)
    try:
        for name, data in files.items():
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(data)
        with (target / MANIFEST).open("x", encoding="utf-8") as stream:
            json.dump(manifest, stream, indent=2, sort_keys=True)
            stream.write("\n")
    except BaseException:
        shutil.rmtree(target)
        raise
    return manifest
