"""Read and update only the selected model settings in the dedicated home."""
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import uuid

from .home import verify_home

MODEL_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,179}\Z")
BACKUP = re.compile(r"config\.studio-backup-[0-9a-f]{32}\.yaml\Z")


def model_id(value):
    if not isinstance(value, str) or not MODEL_ID.fullmatch(value) or "://" in value:
        raise ValueError("ID model tidak valid.")
    return value


def config_file(root):
    return verify_home(root) / "config.yaml"


def load(path):
    import yaml
    raw = path.read_bytes()
    try:
        data = yaml.safe_load(raw)
    except yaml.YAMLError:
        raise ValueError("Konfigurasi YAML tidak valid. Periksa file secara lokal.") from None
    if not isinstance(data, dict):
        raise ValueError("Konfigurasi Hermes harus berupa mapping.")
    return raw, data


def revision(raw):
    return hashlib.sha256(raw).hexdigest()


def read(root):
    raw, data = load(config_file(root))
    model = data.get("model") or {}
    fallbacks = data.get("fallback_providers") or []
    if not isinstance(model, dict) or not isinstance(fallbacks, list):
        raise ValueError("Format model Hermes perlu diperiksa secara lokal.")
    # Return only validated identifiers. Never return raw configuration.
    def safe(value):
        try:
            return model_id(value)
        except ValueError:
            return ""
    first = fallbacks[0] if fallbacks and isinstance(fallbacks[0], dict) else {}
    return {"revision": revision(raw), "provider": safe(model.get("provider")),
            "primary": safe(model.get("default")), "fallback_provider": safe(first.get("provider")),
            "fallback": safe(first.get("model")), "fallback_count": len(fallbacks)}


def save_private(path, raw):
    fd, name = tempfile.mkstemp(prefix=".studio-config-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def backup(path, raw):
    target = path.parent / ("config.studio-backup-" + uuid.uuid4().hex + ".yaml")
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)
    return target


def apply(root, values):
    import yaml
    primary = model_id(values.get("primary"))
    fallback = model_id(values.get("fallback")) if values.get("enable_fallback") is True else None
    path = config_file(root)
    raw, data = load(path)
    if values.get("revision") != revision(raw):
        raise ValueError("Konfigurasi berubah. Muat ulang pengaturan model.")
    model = data.get("model") or {}
    if not isinstance(model, dict):
        raise ValueError("Format model Hermes perlu diperiksa secara lokal.")
    if model.get("provider") != "nous":
        raise ValueError("Pilih Nous melalui Hermes terlebih dahulu, lalu muat ulang pengaturan.")
    data["model"] = {**model, "default": primary}
    data["fallback_providers"] = ([{"provider": "nvidia", "model": fallback}] if fallback else [])
    data.pop("fallback_model", None)  # Hermes also appends the legacy chain.
    payload = yaml.safe_dump(data, allow_unicode=True, sort_keys=False).encode("utf-8")
    if path.read_bytes() != raw:
        raise ValueError("Konfigurasi berubah. Muat ulang pengaturan model.")
    backup(path, raw)
    save_private(path, payload)
    return read(root)


def restore(root):
    path = config_file(root)
    candidates = [p for p in path.parent.iterdir()
                  if BACKUP.fullmatch(p.name) and p.is_file() and not p.is_symlink() and not p.is_junction()]
    if not candidates:
        raise ValueError("Cadangan konfigurasi Studio belum tersedia.")
    latest = max(candidates, key=lambda p: (p.stat().st_mtime_ns, p.name))
    raw, _ = load(latest)
    current = path.read_bytes()
    # Keep the displaced file separately so repeated restore is predictable.
    target = path.parent / ("config.before-restore-" + uuid.uuid4().hex + ".yaml")
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(current)
    save_private(path, raw)
    latest.unlink()
    return read(root)
