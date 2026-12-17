"""Bind reviews to exact files and track scene changes."""
import hashlib
import json


def file_hash(path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def scene_hashes(script) -> dict:
    return {scene["id"]: hashlib.sha256(json.dumps(
        scene, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
        for scene in script["scenes"]}
