import tempfile
import unittest
from pathlib import Path

from engine.state.store import ProjectStore, write_lock


class StateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.store = ProjectStore(self.root, "demo")

    def test_revisions_and_resume(self):
        self.store.save("brief", {"topic":"A"}, {})
        self.store.save("script", {"text":"B"}, {"brief":1})
        self.store.save("audit", {}, {"script":1})
        resumed = ProjectStore(self.root, "demo")
        self.assertEqual(len(resumed.read()["history"]), 3)
        resumed.save("brief", {"topic":"C"}, {}, expected_revision=1)
        current = resumed.read()["current"]
        self.assertTrue(current["script"]["stale"])
        self.assertTrue(current["audit"]["stale"])
        self.assertFalse(current["brief"]["stale"])

    def test_conflict_and_stale_inputs(self):
        self.store.save("brief", {}, {})
        with self.assertRaises(ValueError):
            self.store.save("brief", {}, {})
        with self.assertRaises(ValueError):
            self.store.save("script", {}, {"brief":2})

    def test_cycles(self):
        self.store.save("brief", {}, {})
        self.store.save("script", {}, {"brief":1})
        with self.assertRaises(ValueError):
            self.store.save("brief", {}, {"script":1}, expected_revision=1)

    def test_lock_and_id(self):
        with write_lock(self.store.directory), self.assertRaises(RuntimeError):
            self.store.save("brief", {}, {})
        with self.assertRaises(ValueError):
            ProjectStore(self.root, "../escape")
