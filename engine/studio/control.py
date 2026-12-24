"""Start and stop the owned supervisor without signalling arbitrary PIDs."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from engine.hermes_local.home import verify_home, verify_gateway_home
from engine.hermes_local.ports import check_ports
from engine.hermes_local.process import executable, isolated_env, verify_config_paths
from .state import control_root, read_state, release, request_stop, reserve


def gateway_ready(root: Path, state: dict) -> bool:
    try:
        reported = json.loads((root / ".hermes-runtime" / "gateway_state.json").read_text("utf-8"))
        pid = state.get("gateway_pid")
        return type(pid) is int and pid > 0 and reported.get("pid") == pid and reported.get("gateway_state") == "running"
    except (OSError, ValueError, AttributeError):
        return False


def status(root: Path) -> dict:
    lock = control_root(root) / "gateway.lock"
    if not lock.exists():
        return {"phase": "stopped"}
    state = read_state(lock)
    if time.time() - state["updated_at"] > 90:
        return {**state, "phase": "unresponsive"}
    return {**state, "gateway_ready": gateway_ready(root, state)}


def start(root: Path, hermes: str, ports: list[int]) -> dict:
    home = verify_home(root)
    verify_gateway_home(root, home)
    check_ports(ports)
    command = str(Path(executable(hermes)).absolute())
    verify_config_paths(command, root, home, isolated_env(home))
    try:
        lock, instance = reserve(root)
    except FileExistsError:
        raise ValueError("A Studio gateway is already reserved. Check status before starting.")
    log_path = lock.parent / ("gateway-" + instance + ".log")
    flags = {}
    if os.name == "nt":
        flags["creationflags"] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        flags["start_new_session"] = True
    try:
        with log_path.open("xb") as log:
            process = subprocess.Popen(
                [sys.executable, str(root / "scripts/studio_supervisor.py"),
                 "--instance", instance, "--hermes", command],
                cwd=root, stdin=subprocess.DEVNULL, stdout=log, stderr=log, **flags)
    except BaseException:
        release(lock, instance, {"instance": instance, "reason": "spawn_failed"})
        raise
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if process.poll() is not None:
            if lock.exists():
                release(lock, instance, {"instance": instance, "reason": "supervisor_failed"})
            raise ValueError(f"Supervisor exited; inspect {log_path}")
        try:
            state = read_state(lock)
        except FileNotFoundError:
            raise ValueError(f"Gateway exited; inspect {log_path}")
        if state["phase"] == "running" and gateway_ready(root, state):
            return {**state, "gateway_ready": True, "log": str(log_path)}
        time.sleep(0.2)
    return {**status(root), "log": str(log_path)}


def stop(root: Path, timeout: float = 75, expected_instance: str | None = None) -> dict:
    lock = control_root(root) / "gateway.lock"
    if not lock.exists():
        return {"phase": "stopped"}
    state = read_state(lock)
    if expected_instance is not None and state["instance"] != expected_instance:
        raise ValueError("Gateway berubah. Pemulihan otomatis dibatalkan.")
    request_stop(lock, state["instance"])
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if not lock.exists():
            return {"phase": "stopped", "instance": state["instance"]}
        try:
            if read_state(lock)["instance"] != state["instance"]:
                return {"phase": "stopped", "instance": state["instance"]}
        except FileNotFoundError:
            pass
        time.sleep(0.2)
    raise ValueError("Supervisor did not acknowledge stop. Check status and the local log.")
