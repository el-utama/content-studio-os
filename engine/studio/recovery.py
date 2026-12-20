"""Recover an abandoned reservation only when both recorded processes are gone."""
import os
import time
from .state import control_root, read_state, release


def process_alive(pid: int) -> bool:
    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        raise ValueError("A recorded process ID is required")
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        api = ctypes.WinDLL("kernel32", use_last_error=True)
        api.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        api.OpenProcess.restype = wintypes.HANDLE
        api.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
        api.CloseHandle.argtypes = [wintypes.HANDLE]
        handle = api.OpenProcess(0x1000, False, pid)  # QUERY_LIMITED_INFORMATION
        if not handle:
            if ctypes.get_last_error() == 87:  # ERROR_INVALID_PARAMETER
                return False
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            code = wintypes.DWORD()
            if not api.GetExitCodeProcess(handle, ctypes.byref(code)):
                raise ctypes.WinError(ctypes.get_last_error())
            return code.value == 259  # STILL_ACTIVE
        finally:
            api.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def recover(root):
    lock = control_root(root) / "gateway.lock"
    if not lock.exists():
        return {"phase": "stopped"}
    state = read_state(lock)
    if time.time() - state["updated_at"] <= 90:
        raise ValueError("Reservation is recent. Use stop first.")
    if not state.get("supervisor_pid") or not state.get("gateway_pid"):
        raise ValueError("Process ownership is incomplete. Inspect the local log and processes manually.")
    if process_alive(state["supervisor_pid"]) or process_alive(state["gateway_pid"]):
        raise ValueError("A recorded process is still active. Recovery refused.")
    release(lock, state["instance"], {"instance": state["instance"], "reason": "recovered"})
    return {"phase": "stopped", "reason": "recovered"}
