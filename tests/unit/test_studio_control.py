"""Exercise real disposable child processes without Hermes credentials."""
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from engine.studio.control import status, stop
from engine.studio.recovery import recover
from engine.studio.state import read_state, reserve, write_json
from engine.studio.supervisor import supervise


class StudioControlTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_owned_process_stops_from_another_caller(self):
        lock, instance = reserve(self.root)
        errors = []

        def worker():
            try:
                supervise(lock, instance, [sys.executable, "-c", "import time; time.sleep(60)"],
                          self.root, dict(os.environ), interval=0.05)
            except BaseException as exc:
                errors.append(exc)

        thread = threading.Thread(target=worker)
        thread.start()
        try:
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline and status(self.root)["phase"] == "starting":
                time.sleep(0.05)
            self.assertEqual(status(self.root)["phase"], "running")
            with self.assertRaises(FileExistsError):
                reserve(self.root)
            self.assertEqual(stop(self.root, timeout=10)["phase"], "stopped")
        finally:
            if lock.exists():
                stop(self.root, timeout=10)
            thread.join(timeout=10)
        self.assertFalse(thread.is_alive())
        self.assertEqual(errors, [])
        self.assertEqual(status(self.root)["phase"], "stopped")

    def test_failed_child_releases_reservation(self):
        lock, instance = reserve(self.root)
        with self.assertRaises(OSError):
            supervise(lock, instance, [str(self.root / "missing-executable")], self.root, dict(os.environ))
        self.assertFalse(lock.exists())

    def test_recovery_refuses_live_or_incomplete_state(self):
        lock, instance = reserve(self.root)
        state = read_state(lock)
        with self.assertRaises(ValueError):
            recover(self.root)
        state.update(updated_at=0, supervisor_pid=123, gateway_pid=456)
        write_json(lock / "state.json", state)
        with patch("engine.studio.recovery.process_alive", return_value=True):
            with self.assertRaises(ValueError):
                recover(self.root)
        with patch("engine.studio.recovery.process_alive", return_value=False):
            self.assertEqual(recover(self.root)["reason"], "recovered")
