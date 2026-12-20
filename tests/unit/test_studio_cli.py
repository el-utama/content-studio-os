"""Exercise the public CLI with a disposable fake Hermes executable."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipIf(os.name == "nt", "Executable fixture uses a POSIX shebang")
class StudioCliTests(unittest.TestCase):
    def test_managed_lifecycle(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "engine").mkdir()
            shutil.copy(ROOT / "engine/__init__.py", root / "engine")
            for name in ("environment", "hermes_local", "studio"):
                shutil.copytree(ROOT / "engine" / name, root / "engine" / name,
                                ignore=shutil.ignore_patterns("__pycache__"))
            (root / "scripts").mkdir()
            for name in ("studio.py", "studio_supervisor.py", "hermes_local.py"):
                shutil.copy(ROOT / "scripts" / name, root / "scripts")
            fake = root / "fake-hermes"
            fake.write_text(f"""#!{sys.executable}
import json, os, sys, time
from pathlib import Path
home = Path(os.environ["HERMES_HOME"])
args = sys.argv[1:]
if args == ["config", "path"]:
    print(home / "config.yaml")
elif args == ["config", "env-path"]:
    print(home / ".env")
elif args == ["gateway", "run", "--no-supervise"]:
    (home / "gateway_state.json").write_text(json.dumps({{"pid": os.getpid(), "gateway_state": "running"}}))
    time.sleep(60)
else:
    sys.exit(1)
""", encoding="utf-8")
            fake.chmod(0o700)

            def cli(*args):
                return subprocess.run([sys.executable, str(root / "scripts/studio.py"),
                                       "--hermes", str(fake), *args], cwd=root,
                                      text=True, capture_output=True, timeout=40, check=True)

            subprocess.run([sys.executable, str(root / "scripts/hermes_local.py"), "init"],
                           cwd=root, check=True, capture_output=True)
            try:
                cli("start", "--no-tcp")
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline:
                    state = json.loads(cli("status").stdout)
                    if state.get("gateway_ready"):
                        break
                    time.sleep(0.1)
                self.assertTrue(state["gateway_ready"])
                duplicate = subprocess.run([sys.executable, str(root / "scripts/studio.py"),
                                           "--hermes", str(fake), "start", "--no-tcp"],
                                          cwd=root, capture_output=True, timeout=40)
                self.assertNotEqual(duplicate.returncode, 0)
            finally:
                cli("stop")
            self.assertEqual(json.loads(cli("status").stdout)["phase"], "stopped")
