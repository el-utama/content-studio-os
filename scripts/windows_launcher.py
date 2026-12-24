"""Windowed Windows bootstrap for the portable Studio folder."""
import ctypes
import json
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import sys
import threading
import urllib.request
import webbrowser


def root_dir():
    return Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[1]


def message(text, question=False):
    box = ctypes.windll.user32.MessageBoxW
    box.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint]
    box.restype = ctypes.c_int
    return box(None, text, "Content Studio", 0x24 if question else 0x10)


def hidden_flags():
    return subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


def python_runtime(root):
    candidates = []
    local = root / ".venv" / "Scripts" / "python.exe"
    if local.is_file():
        candidates.append([str(local)])
    if py := shutil.which("py"):
        candidates.append([py, "-3.14"])
    if python := shutil.which("python"):
        candidates.append([python])
    probe = "import json,sys; print(json.dumps([list(sys.version_info[:2]),sys.executable]))"
    for candidate in candidates:
        try:
            result = subprocess.run([*candidate, "-c", probe], capture_output=True, text=True,
                                    timeout=12, creationflags=hidden_flags(), check=False)
            version, exe = json.loads(result.stdout.strip())
            if result.returncode == 0 and version == [3, 14] and Path(exe).is_file():
                return exe
        except (OSError, ValueError, TypeError, subprocess.SubprocessError):
            continue
    return None


def start_panel(root, python):
    child = subprocess.Popen([python, str(root / "scripts/studio_panel.py"), "--no-browser"],
                             cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, text=True, creationflags=hidden_flags(),
                             env={**os.environ, "STUDIO_BACKGROUND": "1"})
    lines = queue.Queue()

    def read_startup():
        try:
            lines.put(child.stdout.readline().strip())
        finally:
            child.stdout.close()

    threading.Thread(target=read_startup, daemon=True).start()
    try:
        line = lines.get(timeout=30)
        match = re.fullmatch(r"Content Studio: (http://127\.0\.0\.1:\d+)", line)
        if not match or child.poll() is not None:
            raise RuntimeError("Panel did not start")
        return child, match.group(1)
    except (queue.Empty, RuntimeError):
        if child.poll() is None:
            child.terminate()
        child.wait(timeout=10)
        raise RuntimeError("Panel did not start") from None


def smoke(root, python, report):
    """Exercise the packaged launcher without opening a browser."""
    child, origin = start_panel(root, python)
    try:
        page = urllib.request.urlopen(origin, timeout=10).read().decode()
        token = re.search(r'name="studio-token" content="([^"]+)"', page).group(1)
        headers = {"X-Studio-Token": token, "Origin": origin, "Content-Type": "application/json"}
        request = urllib.request.Request(origin + "/api/status", headers=headers)
        status = json.load(urllib.request.urlopen(request, timeout=10))
        request = urllib.request.Request(origin + "/api/close", b"{}", headers)
        urllib.request.urlopen(request, timeout=10).close()
        child.wait(timeout=15)
        if child.returncode != 0:
            raise RuntimeError("Panel exited with an error")
        Path(report).write_text(json.dumps({"status": "pass", "gateway": status["gateway"],
                                            "python": "3.14"}), encoding="utf-8")
    finally:
        if child.poll() is None:
            child.terminate()
            child.wait(timeout=10)


def main():
    root = root_dir()
    testing = len(sys.argv) == 3 and sys.argv[1] == "--smoke"
    if os.name != "nt":
        return 2
    if not (root / "scripts/studio_panel.py").is_file() or not (root / "engine/studio/web/index.html").is_file():
        if not testing:
            message("Ekstrak seluruh paket Content Studio terlebih dahulu. Jalankan aplikasi dari folder hasil ekstraksi.")
        return 1
    if getattr(sys, "frozen", False):
        # Restore the normal DLL search path before starting external programs.
        ctypes.windll.kernel32.SetDllDirectoryW(None)
    python = python_runtime(root)
    if not python:
        if not testing and message("Python 3.14 belum ditemukan. Buka halaman unduhan Python untuk Windows?", True) == 6:
            webbrowser.open("https://www.python.org/downloads/windows/")
        return 1
    try:
        if testing:
            smoke(root, python, sys.argv[2])
        else:
            _, origin = start_panel(root, python)
            try:
                opened = webbrowser.open(origin)
            except webbrowser.Error:
                opened = False
            if not opened:
                message("Buka alamat ini di browser: " + origin)
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, webbrowser.Error):
        if not testing:
            message("Panel gagal dibuka. Pastikan seluruh folder hasil ekstraksi masih tersedia.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
