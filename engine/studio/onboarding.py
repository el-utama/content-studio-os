"""Launch interactive Hermes only after verifying the dedicated home."""
import os
import re
import subprocess
import sys

from engine.hermes_local.home import verify_home
from engine.hermes_local.process import executable, isolated_env, verify_config_paths
from . import control


def stopped(root):
    if control.status(root)["phase"] != "stopped":
        raise ValueError("Hentikan gateway terkelola sebelum mengubah pengaturan Hermes.")


def interactive(root, hermes, action):
    if os.name != "nt" or action not in ("model", "chat"):
        raise ValueError("Hermes interaktif dari panel tersedia di Windows.")
    stopped(root)
    home = verify_home(root)
    command = executable(hermes)
    if not command.lower().endswith(".exe"):
        raise ValueError("Pilih executable Hermes Windows (.exe).")
    env = isolated_env(home)
    verify_config_paths(command, root, home, env)
    process = subprocess.Popen([sys.executable, str(root / "scripts/studio_interactive.py"), command, action],
                               cwd=root, env=env, creationflags=subprocess.CREATE_NEW_CONSOLE)
    return process.wait()


def version_info(hermes):
    from engine.environment.doctor import executable as inspect_executable
    report = inspect_executable(hermes)
    match = re.search(r"(?<![0-9])(\d+\.\d+\.\d+)(?![0-9])", report.get("detail", "")) if report["available"] else None
    version = match.group(1) if match else None
    if not report["available"]:
        return {"name": "Kompatibilitas Hermes", "available": False, "detail": "Executable belum ditemukan"}
    return {"name": "Kompatibilitas Hermes", "available": version == "0.19.0",
            "detail": (f"{version} · pengujian proyek eksperimental" if version == "0.19.0"
                       else f"{version or 'Versi tidak dikenali'} · belum diverifikasi proyek")}


def gateway_test(root, hermes, ports):
    stopped(root)
    result = control.start(root, hermes, ports)
    instance = result.get("instance")
    try:
        if not result.get("gateway_ready"):
            raise ValueError("Gateway belum siap. Periksa log gateway lokal.")
    finally:
        if instance:
            control.stop(root, expected_instance=instance)
    if not instance:
        raise ValueError("Kepemilikan gateway uji tidak dapat diverifikasi.")
    return {"message": "Gateway uji siap dan telah dihentikan.", "log": result.get("log")}
