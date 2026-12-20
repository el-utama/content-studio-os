"""Check the local panel's HTTP boundary and allowlisted actions."""
import http.client
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

from engine.studio.panel_jobs import PanelJobs
from engine.studio.panel_server import PanelServer


class PanelTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.server = PanelServer(self.root)
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()
        self.addCleanup(self.close)

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def request(self, method, path, data=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        connection.request(method, path, body=json.dumps(data) if data is not None else None,
                           headers=headers or {})
        response = connection.getresponse()
        result = response.status, response.read()
        connection.close()
        return result

    def headers(self):
        return {"X-Studio-Token": self.server.token, "Origin": self.server.origin,
                "Content-Type": "application/json"}

    def test_page_assets_and_access_boundary(self):
        status, body = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(self.server.token.encode(), body)
        for asset in ("/panel.css", "/panel.js"):
            self.assertEqual(self.request("GET", asset)[0], 200)
        self.assertEqual(self.request("GET", "/api/status")[0], 404)
        self.assertEqual(self.request("GET", "/", headers={"Host": "evil.example"})[0], 403)
        self.assertEqual(self.request("GET", "/api/status", headers=self.headers())[0], 200)
        self.assertEqual(self.request("GET", "/../pyproject.toml")[0], 404)

    def test_post_requires_token_origin_and_allowed_action(self):
        body = {"action": "stop", "options": {}}
        self.assertEqual(self.request("POST", "/api/action", body)[0], 403)
        wrong = {**self.headers(), "Origin": "https://evil.example"}
        self.assertEqual(self.request("POST", "/api/action", body, wrong)[0], 403)
        self.assertEqual(self.request("POST", "/api/action", {"action": "shell"}, self.headers())[0], 400)
        self.assertEqual(self.request("POST", "/api/action", {"action": "start"}, self.headers())[0], 400)

    def test_settings_and_job_result(self):
        with patch.object(PanelJobs, "_run", autospec=True):
            job = self.server.jobs.submit("doctor", {"hermes": "/example/hermes"})
        self.assertEqual(job["action"], "doctor")
        saved = PanelJobs(self.root).settings_snapshot()
        self.assertEqual(saved["hermes"], "/example/hermes")
        with self.assertRaises(ValueError):
            self.server.jobs.submit("stop", {})


class PanelLauncherTests(unittest.TestCase):
    def test_launcher_serves_and_closes(self):
        import subprocess
        import sys
        from pathlib import Path
        root = Path(__file__).resolve().parents[2]
        process = subprocess.Popen([sys.executable, str(root / "scripts/studio_panel.py"), "--no-browser"],
                                   cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            line = process.stdout.readline().strip()
            origin = line.removeprefix("Content Studio: ")
            self.assertTrue(origin.startswith("http://127.0.0.1:"))
            import re
            import urllib.request
            page = urllib.request.urlopen(origin, timeout=5).read().decode()
            token = re.search(r'name="studio-token" content="([^"]+)"', page).group(1)
            headers = {"X-Studio-Token": token, "Origin": origin, "Content-Type": "application/json"}
            request = urllib.request.Request(origin + "/api/close", b"{}", headers)
            self.assertTrue(json.load(urllib.request.urlopen(request, timeout=5))["closed"])
            self.assertEqual(process.wait(timeout=10), 0)
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=10)
            process.stdout.close()
            process.stderr.close()
