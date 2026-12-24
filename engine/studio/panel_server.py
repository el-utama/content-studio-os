"""Loopback-only HTTP server for the Studio control panel."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hmac
import json
import os
from pathlib import Path
import secrets
import threading
from urllib.parse import urlsplit

from .control import status
from .panel_jobs import PanelJobs
from .windows_shortcut import available

ASSETS = Path(__file__).with_name("web")
FILES = {"/": ("index.html", "text/html; charset=utf-8"),
         "/panel.css": ("panel.css", "text/css; charset=utf-8"),
         "/panel.js": ("panel.js", "text/javascript; charset=utf-8")}


class PanelServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, root, port=0):
        self.root = root
        self.token = secrets.token_urlsafe(32)
        self.jobs = PanelJobs(root)
        super().__init__(("127.0.0.1", port), Handler)
        self.origin = f"http://127.0.0.1:{self.server_port}"


class Handler(BaseHTTPRequestHandler):
    server: PanelServer

    def log_message(self, fmt, *args):
        pass

    def reply(self, code, data, content_type="application/json; charset=utf-8"):
        body = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        self.wfile.write(body)

    def valid_host(self):
        return self.headers.get("Host") == self.server.origin.removeprefix("http://")

    def authorized(self):
        token = self.headers.get("X-Studio-Token", "")
        return self.valid_host() and hmac.compare_digest(token.encode("utf-8"), self.server.token.encode("ascii"))

    def do_GET(self):
        if not self.valid_host():
            return self.reply(403, {"error": "Akses ditolak."})
        path = urlsplit(self.path).path
        if path in FILES:
            name, mime = FILES[path]
            data = (ASSETS / name).read_bytes()
            if path == "/":
                data = data.replace(b"__STUDIO_TOKEN__", self.server.token.encode())
            return self.reply(200, data, mime)
        if path == "/api/status" and self.authorized():
            try:
                state = status(self.server.root)
                return self.reply(200, {"gateway": {k: state.get(k) for k in ("phase", "gateway_ready")},
                                        "job": self.server.jobs.snapshot(),
                                        "settings": self.server.jobs.settings_snapshot(),
                                        "windows_interactive": os.name == "nt",
                                        "desktop_shortcut": available(self.server.root)})
            except (OSError, ValueError, KeyError):
                return self.reply(500, {"error": "Status gateway tidak dapat dibaca."})
        if path == "/api/log" and self.authorized():
            try:
                return self.reply(200, {"text": self.server.jobs.log_tail()})
            except (OSError, ValueError):
                return self.reply(404, {"error": "Rincian belum tersedia."})
        return self.reply(404, {"error": "Halaman tidak ditemukan."})

    def do_POST(self):
        if not self.authorized() or self.headers.get("Origin") != self.server.origin:
            return self.reply(403, {"error": "Akses ditolak."})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192 or self.headers.get_content_type() != "application/json":
                raise ValueError("Permintaan tidak valid.")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Permintaan tidak valid.")
            path = urlsplit(self.path).path
            if path == "/api/action":
                job = self.server.jobs.submit(data.get("action"), data.get("options", {}))
                return self.reply(202, {"job": job})
            if path == "/api/close":
                job = self.server.jobs.snapshot()
                if job and job["state"] == "running":
                    raise ValueError("Tunggu proses selesai sebelum menutup panel.")
                self.reply(200, {"closed": True})
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                return
            return self.reply(404, {"error": "Tindakan tidak ditemukan."})
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            return self.reply(400, {"error": str(exc)})
