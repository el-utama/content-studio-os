"""Local ownership and control state for one gateway per clone."""
import json
import os
from pathlib import Path
import time
import uuid


def control_root(root: Path) -> Path:
    path = root.resolve() / ".studio-runtime"
    if path.is_symlink() or path.is_junction():
        raise ValueError("Studio runtime must not be a link")
    path.mkdir(mode=0o700, exist_ok=True)
    return path


def write_json(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    try:
        with tmp.open("x", encoding="utf-8") as stream:
            json.dump(data, stream)
        for attempt in range(10):
            try:
                os.replace(tmp, path)
                break
            except PermissionError:
                if os.name != "nt" or attempt == 9:
                    raise
                time.sleep(0.05 * (attempt + 1))
    finally:
        tmp.unlink(missing_ok=True)


def read_state(lock: Path) -> dict:
    if lock.is_symlink() or lock.is_junction() or (lock / "state.json").is_symlink():
        raise ValueError("Invalid Studio control directory")
    data = json.loads((lock / "state.json").read_text("utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("instance"), str):
        raise ValueError("Invalid Studio state")
    return data


def reserve(root: Path) -> tuple[Path, str]:
    base = control_root(root)
    lock = base / "gateway.lock"
    lock.mkdir(mode=0o700)
    instance = uuid.uuid4().hex
    try:
        write_json(lock / "state.json", {"instance": instance, "phase": "starting",
                   "supervisor_pid": None, "gateway_pid": None, "updated_at": time.time()})
    except BaseException:
        lock.rmdir()
        raise
    return lock, instance


def release(lock: Path, instance: str, result: dict) -> None:
    if read_state(lock)["instance"] != instance:
        raise ValueError("Studio instance changed")
    write_json(lock.parent / "last-gateway.json", result)
    for name in ("stop", "state.json"):
        (lock / name).unlink(missing_ok=True)
    lock.rmdir()


def request_stop(lock: Path, instance: str) -> None:
    state = read_state(lock)
    if state["instance"] != instance:
        raise ValueError("Studio instance changed")
    # The supervisor ignores requests for a different instance.
    write_json(lock / "stop", {"instance": instance})
