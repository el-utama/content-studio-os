"""Test isolation helpers without installing or starting a gateway."""
import os
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch

from engine.hermes_local.home import initialize_home, verify_home, verify_gateway_home
from engine.hermes_local.ports import check_ports
from engine.hermes_local.process import isolated_env, verify_config_paths


class HermesLocalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_init_never_adopts_existing_home(self):
        (self.root / ".hermes-runtime").mkdir()
        with self.assertRaises(ValueError):
            initialize_home(self.root)

    def test_home_is_idempotent_and_config_is_not_overwritten(self):
        home = initialize_home(self.root)
        config = home / "config.yaml"
        config.write_text("custom: true\n", encoding="utf-8")
        self.assertEqual(initialize_home(self.root), home)
        self.assertEqual(config.read_text("utf-8"), "custom: true\n")
        self.assertEqual(verify_home(self.root), home)

    def test_environment_does_not_inherit_other_hermes_or_tokens(self):
        with patch.dict(os.environ, {"HERMES_HOME": "/old", "HERMES_PROFILE": "old",
                                     "NVIDIA_API_KEY": "secret", "TELEGRAM_BOT_TOKEN": "secret"}):
            env = isolated_env(self.root)
        self.assertEqual(env["HERMES_HOME"], str(self.root))
        for key in ("HERMES_PROFILE", "NVIDIA_API_KEY", "TELEGRAM_BOT_TOKEN"):
            self.assertNotIn(key, env)

    def test_probe_rejects_other_home(self):
        home = initialize_home(self.root)
        with patch("engine.hermes_local.process.subprocess.run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = str(home / "config.yaml")
            with self.assertRaises(ValueError):
                verify_config_paths("hermes", self.root, home, {})
            run.side_effect = [
                type("Result", (), {"returncode": 0, "stdout": str(home / "config.yaml")})(),
                type("Result", (), {"returncode": 0, "stdout": str(home / ".env")})(),
            ]
            verify_config_paths("hermes", self.root, home, {})

    def test_gateway_rejects_shared_profile_or_project_env(self):
        home = initialize_home(self.root)
        verify_gateway_home(self.root, home)
        (self.root / ".env").touch()
        with self.assertRaises(ValueError):
            verify_gateway_home(self.root, home)
        (self.root / ".env").unlink()
        (home / "profiles" / "other").mkdir(parents=True)
        with self.assertRaises(ValueError):
            verify_gateway_home(self.root, home)

    def test_port_collision(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            with self.assertRaises(ValueError):
                check_ports([sock.getsockname()[1]])
        with self.assertRaises(ValueError):
            check_ports([0])
