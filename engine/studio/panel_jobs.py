"""Allowlisted panel operations run outside the HTTP request thread."""
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import uuid

from . import control
from .state import control_root, write_json


class PanelJobs:
    def __init__(self, root: Path):
        self.root = root
        self.lock = threading.Lock()
        self.job = None
        self.settings = {"hermes": "hermes", "ports": [], "no_tcp": False, "renderer": True}
        try:
            saved = json.loads((root / ".studio-runtime" / "panel-settings.json").read_text("utf-8"))
            if isinstance(saved, dict):
                if isinstance(saved.get("hermes"), str) and len(saved["hermes"]) <= 4096:
                    self.settings["hermes"] = saved["hermes"]
                if isinstance(saved.get("ports"), list) and all(
                        type(p) is int and 1 <= p <= 65535 for p in saved["ports"]):
                    self.settings["ports"] = saved["ports"]
                for key in ("no_tcp", "renderer"):
                    if type(saved.get(key)) is bool:
                        self.settings[key] = saved[key]
        except (OSError, ValueError):
            pass

    def settings_snapshot(self):
        with self.lock:
            return dict(self.settings)

    def snapshot(self):
        with self.lock:
            return dict(self.job) if self.job else None

    def configure(self, hermes):
        if not isinstance(hermes, str) or len(hermes) > 4096 or "\0" in hermes:
            raise ValueError("Lokasi Hermes tidak valid.")
        return hermes.strip() or "hermes"

    def submit(self, action, options):
        allowed = {"setup", "doctor", "check", "test", "start", "stop", "recover", "project", "shortcut",
                   "hermes_model", "hermes_chat", "models_read", "models_apply", "models_restore", "gateway_test"}
        if action not in allowed:
            raise ValueError("Tindakan tidak dikenal.")
        if not isinstance(options, dict):
            raise ValueError("Pilihan tidak valid.")
        ports = options.get("ports", [])
        if not isinstance(ports, list) or any(type(p) is not int or not 1 <= p <= 65535 for p in ports):
            raise ValueError("Port harus berupa angka 1–65535.")
        if action in ("start", "gateway_test") and ports and options.get("no_tcp") is True:
            raise ValueError("Pilih port atau tanpa TCP.")
        if action in ("start", "gateway_test") and not ports and options.get("no_tcp") is not True:
            raise ValueError("Pilih tanpa listener TCP atau masukkan port.")
        with self.lock:
            if self.job and self.job["state"] == "running":
                raise ValueError("Masih ada proses pemeriksaan atau instalasi.")
            hermes = self.configure(options.get("hermes", self.settings["hermes"]))
            self.settings.update(hermes=hermes)
            if action == "start":
                self.settings.update(ports=ports, no_tcp=options.get("no_tcp") is True)
            if action == "setup":
                self.settings["renderer"] = options.get("renderer") is True
            write_json(control_root(self.root) / "panel-settings.json", self.settings)
            job_id = uuid.uuid4().hex
            self.job = {"id": job_id, "action": action, "state": "running"}
        thread = threading.Thread(target=self._run, args=(job_id, action, options, ports, hermes))
        thread.start()
        return self.snapshot()

    def _run(self, job_id, action, options, ports, hermes):
        log_path = None
        details = None
        models = None
        try:
            if action == "start":
                result = control.start(self.root, hermes, ports)
                message = "Gateway siap." if result.get("gateway_ready") else "Gateway belum siap. Periksa status dan log."
                success = bool(result.get("gateway_ready"))
                if result.get("log"):
                    log_path = Path(result["log"])
            elif action == "stop":
                control.stop(self.root)
                message, success = "Gateway dihentikan.", True
            elif action == "gateway_test":
                from .onboarding import gateway_test
                result = gateway_test(self.root, hermes, ports)
                message, success = result["message"], True
                if result.get("log"):
                    log_path = Path(result["log"])
            elif action in ("hermes_model", "hermes_chat"):
                from .onboarding import interactive
                code = interactive(self.root, hermes, action.removeprefix("hermes_"))
                message = "Hermes ditutup." if code == 0 else "Hermes berhenti dengan kesalahan."
                success = code == 0
            elif action in ("models_read", "models_apply", "models_restore"):
                from .model_settings import worker
                from .onboarding import stopped
                if action != "models_read":
                    stopped(self.root)
                models = worker(self.root, action.removeprefix("models_"), options.get("models", {}))
                message, success = "Pengaturan model diperbarui." if action != "models_read" else "Pengaturan model dimuat.", True
            elif action == "shortcut":
                from .windows_shortcut import create
                create(self.root)
                message, success = "Shortcut Desktop berhasil dibuat.", True
            elif action == "recover":
                from .recovery import recover
                recover(self.root)
                message, success = "Reservasi diperiksa dan dibersihkan.", True
            else:
                if action == "project":
                    command = [sys.executable, str(self.root / "scripts/hermes_local.py"),
                               "--hermes", hermes, "project", "create"]
                else:
                    command = [sys.executable, str(self.root / "scripts/studio.py"),
                               "--hermes", hermes, action]
                    if action == "setup" and options.get("renderer") is True:
                        command.append("--renderer")
                folder = control_root(self.root) / "panel-logs"
                folder.mkdir(mode=0o700, exist_ok=True)
                if folder.is_symlink() or folder.is_junction():
                    raise ValueError("Folder log tidak valid.")
                log_path = folder / (job_id + ".log")
                fd = os.open(log_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                with os.fdopen(fd, "wb") as log:
                    result = subprocess.run(command, cwd=self.root, stdin=subprocess.DEVNULL,
                                            stdout=log, stderr=subprocess.STDOUT, check=False,
                                            creationflags=(subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0),
                                            env={**os.environ, "STUDIO_BACKGROUND": "1"})
                success = result.returncode == 0
                hints = {
                    "setup": "Periksa koneksi internet, Python 3.14, dan perangkat render.",
                    "check": "Periksa hasil setup dan lokasi executable Hermes.",
                    "project": "Periksa lokasi Hermes dan home khusus.",
                    "test": "Ada tes yang gagal. Lihat rincian untuk penyebabnya.",
                    "doctor": "Pemeriksaan perangkat gagal.",
                }
                message = "Selesai." if success else hints.get(action, "Periksa rincian lokal.")
                if action == "doctor" and success:
                    report = json.loads(log_path.read_text("utf-8"))
                    from .diagnostics import summarize
                    details = summarize(report, self.root, hermes)
                    missing = [item["name"] for item in details if not item["available"]]
                    message = "Pemeriksaan selesai."
                    if missing:
                        message += " Belum ditemukan atau tidak sesuai: " + ", ".join(missing) + "."
                    success = report["python_supported"]
            final = {"id": job_id, "action": action, "state": "done" if success else "failed",
                     "message": message}
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            text = str(exc)
            if "Dedicated home" in text:
                text = "Siapkan Studio terlebih dahulu."
            elif "Hermes executable not found" in text:
                text = "Hermes belum ditemukan. Isi lokasinya di pengaturan gateway."
            elif "already reserved" in text:
                text = "Gateway sudah memiliki proses terkelola. Periksa status."
            elif "TCP port" in text:
                text = "Port yang dipilih sedang dipakai. Periksa pengaturan gateway."
            else:
                text = "Periksa konfigurasi dan status gateway. " + text
            final = {"id": job_id, "action": action, "state": "failed", "message": text}
        except Exception:
            final = {"id": job_id, "action": action, "state": "failed",
                     "message": "Terjadi kesalahan. Periksa konfigurasi lokal."}
        if details is not None:
            final["details"] = details
        if models is not None:
            final["models"] = models
        if log_path:
            final["log"] = str(log_path)
        with self.lock:
            self.job = final


    def log_tail(self):
        job = self.snapshot()
        if not job or not job.get("log"):
            raise ValueError("Rincian belum tersedia.")
        base = (self.root / ".studio-runtime").resolve()
        path = Path(job["log"]).resolve()
        if path.parent not in (base, base / "panel-logs") or path.suffix != ".log":
            raise ValueError("Lokasi log tidak valid.")
        with path.open("rb") as stream:
            stream.seek(0, os.SEEK_END)
            stream.seek(max(0, stream.tell() - 16384))
            return stream.read().decode("utf-8", errors="replace")
