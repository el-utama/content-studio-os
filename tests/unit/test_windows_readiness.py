"""Model configuration and isolated onboarding safety tests."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from engine.hermes_local import model_config
from engine.hermes_local.home import initialize_home
from engine.studio import onboarding


class ModelConfigTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.home = initialize_home(self.root)
        self.path = self.home / "config.yaml"
        self.original = json.dumps({"model": {"provider": "nous", "default": "old/model"},
                                    "skills": {"external_dirs": ["../skills"]},
                                    "private_setting": "secret",
                                    "fallback_model": {"provider": "old", "model": "old"}}).encode()
        self.path.write_bytes(self.original)

    def test_apply_restore_and_no_secret_in_view(self):
        view = model_config.read(self.root)
        self.assertNotIn("secret", json.dumps(view))
        updated = model_config.apply(self.root, {"revision": view["revision"],
            "primary": "openai/example", "fallback": "nvidia/example", "enable_fallback": True})
        self.assertEqual(updated["fallback_provider"], "nvidia")
        import yaml
        data = yaml.safe_load(self.path.read_bytes())
        self.assertNotIn("fallback_model", data)
        self.assertEqual(data["private_setting"], "secret")
        self.assertEqual(data["skills"]["external_dirs"], ["../skills"])
        model_config.restore(self.root)
        self.assertEqual(self.path.read_bytes(), self.original)

    def test_reject_stale_or_invalid_configuration(self):
        view = model_config.read(self.root)
        self.path.write_bytes(self.original + b" ")
        with self.assertRaises(ValueError):
            model_config.apply(self.root, {"revision": view["revision"], "primary": "ok"})
        with self.assertRaises(ValueError):
            model_config.model_id("https://example.com")
        self.path.write_text('{"model":{"provider":"other","default":"old"}}')
        with self.assertRaises(ValueError):
            model_config.apply(self.root, {"revision": model_config.read(self.root)["revision"],
                                           "primary": "new"})

    def test_disabled_fallback_and_restore_without_backup(self):
        with self.assertRaises(ValueError):
            model_config.restore(self.root)
        view = model_config.read(self.root)
        result = model_config.apply(self.root, {"revision": view["revision"],
                                                "primary": "test/model", "enable_fallback": False})
        self.assertEqual(result["fallback_count"], 0)


class GatewayTestTests(unittest.TestCase):
    @patch("engine.studio.onboarding.control.stop")
    @patch("engine.studio.onboarding.control.start")
    @patch("engine.studio.onboarding.stopped")
    def test_stops_only_its_own_gateway(self, stopped, start, stop):
        start.return_value = {"instance": "test-instance", "gateway_ready": True}
        result = onboarding.gateway_test(Path("repo"), "hermes", [])
        self.assertIn("dihentikan", result["message"])
        stop.assert_called_once_with(Path("repo"), expected_instance="test-instance")

    @patch("engine.studio.onboarding.control.stop")
    @patch("engine.studio.onboarding.control.start")
    @patch("engine.studio.onboarding.stopped")
    def test_failed_readiness_still_stops_owned_gateway(self, stopped, start, stop):
        start.return_value = {"instance": "test-instance", "gateway_ready": False}
        with self.assertRaises(ValueError):
            onboarding.gateway_test(Path("repo"), "hermes", [])
        stop.assert_called_once_with(Path("repo"), expected_instance="test-instance")

    @patch("engine.studio.onboarding.control.stop")
    @patch("engine.studio.onboarding.control.start", side_effect=ValueError("already running"))
    @patch("engine.studio.onboarding.stopped")
    def test_failed_start_does_not_stop_another_gateway(self, stopped, start, stop):
        with self.assertRaises(ValueError):
            onboarding.gateway_test(Path("repo"), "hermes", [])
        stop.assert_not_called()


class VersionTests(unittest.TestCase):
    @patch("engine.environment.doctor.executable")
    def test_version_with_v_prefix(self, inspect):
        inspect.return_value = {"available": True, "detail": "Hermes Agent v0.19.0 (release)"}
        self.assertTrue(onboarding.version_info("hermes")["available"])

    @patch("engine.environment.doctor.executable")
    def test_unknown_version_is_not_verified(self, inspect):
        inspect.return_value = {"available": True, "detail": "Hermes Agent v0.20.0"}
        self.assertFalse(onboarding.version_info("hermes")["available"])
