"""Atomic, revisioned project state. Concurrent writers fail fast."""
import json
import os
import re
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from engine.validation.paths import resolve_artifact

IDENTIFIER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


def check_id(value: str) -> str:
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise ValueError("IDs must contain only letters, digits, underscores and hyphens")
    return value


def atomic_write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".state-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


@contextmanager
def write_lock(directory: Path):
    directory.mkdir(parents=True, exist_ok=True)
    lock = directory / ".state.lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise RuntimeError("Project is locked by another writer") from exc
    try:
        os.close(fd)
        yield
    finally:
        lock.unlink(missing_ok=True)


class ProjectStore:
    def __init__(self, projects_root: Path, project_id: str):
        self.directory = resolve_artifact(projects_root, check_id(project_id))
        self.project_id = project_id
        self.path = self.directory / "state.json"

    def read(self) -> dict:
        if self.path.is_symlink():
            raise ValueError("State file must not be a symlink")
        if not self.path.exists():
            return {"schema_version": "1.0", "project_id": self.project_id,
                    "current": {}, "history": []}
        state = json.loads(self.path.read_text("utf-8"))
        if state["project_id"] != self.project_id or state["schema_version"] != "1.0":
            raise ValueError("Incompatible project state")
        return state

    def save(self, artifact_id: str, payload: dict, inputs: dict[str, int],
             expected_revision: int = 0) -> dict:
        """Save a revision, marking dependent current artifacts stale."""
        check_id(artifact_id)
        with write_lock(self.directory):
            state = self.read()
            current = state["current"]
            previous = current.get(artifact_id, {}).get("revision", 0)
            if previous != expected_revision:
                raise ValueError(f"Revision conflict: expected {expected_revision}, found {previous}")
            for key, revision in inputs.items():
                if key == artifact_id:
                    raise ValueError("An artifact cannot depend on itself")
                ref = current.get(key)
                if not ref or ref["revision"] != revision or ref["stale"]:
                    raise ValueError(f"Missing or stale input: {key}@{revision}")
            # Refuse cycles, including a dependency on an existing descendant.
            def depends_on(key, target, visited):
                if key == target:
                    return True
                if key in visited:
                    return False
                visited.add(key)
                return any(depends_on(x, target, visited)
                           for x in current.get(key, {}).get("inputs", {}))
            if any(depends_on(key, artifact_id, set()) for key in inputs):
                raise ValueError("Artifact dependency cycle")
            revision = previous + 1
            record = {"artifact_id": artifact_id, "revision": revision, "inputs": inputs,
                      "payload": payload, "stale": False,
                      "created_at": datetime.now(timezone.utc).isoformat()}
            # Invalidate all descendants before installing the new revision.
            changed = {artifact_id}
            while True:
                more = {key for key, value in current.items()
                        if key not in changed and changed.intersection(value["inputs"])}
                if not more:
                    break
                changed.update(more)
            for key in changed - {artifact_id}:
                current[key]["stale"] = True
            current[artifact_id] = {key: record[key] for key in ("revision", "inputs", "stale")}
            state["history"].append(record)
            atomic_write(self.path, state)
            return record
