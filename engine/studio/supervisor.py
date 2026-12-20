"""Supervise only the Hermes child created by this instance."""
import json
import os
import time
from .children import OwnedChild
from .state import read_state, release, write_json


def supervise(lock, instance, command, cwd, env, interval=0.5):
    state = read_state(lock)
    if state["instance"] != instance:
        raise ValueError("Studio instance changed")
    state.update(supervisor_pid=os.getpid(), updated_at=time.time())
    write_json(lock / "state.json", state)
    child = None
    result = {"instance": instance, "exit_code": None, "reason": "startup_failed"}
    try:
        child = OwnedChild(command, cwd, env)
        state.update(phase="running", gateway_pid=child.pid)
        while child.poll() is None:
            state["updated_at"] = time.time()
            write_json(lock / "state.json", state)
            try:
                request = json.loads((lock / "stop").read_text("utf-8"))
            except FileNotFoundError:
                request = {}
            if request.get("instance") == instance:
                result["reason"] = "stop_requested"
                child.stop()
                break
            time.sleep(interval)
        else:
            result["reason"] = "gateway_exited"
        result["exit_code"] = child.wait()
    finally:
        if child is not None:
            try:
                if child.poll() is None:
                    child.stop()
            finally:
                child.close()
        if child is None or child.poll() is not None:
            release(lock, instance, result)
    return 0
