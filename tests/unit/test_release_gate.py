import unittest
from pathlib import Path

from engine.release.gate import live_evidence_errors, task_gate


class ReleaseGateTests(unittest.TestCase):
    def test_live_evidence_required(self):
        self.assertTrue(live_evidence_errors(None))
        data = {"hermes_version": "0.19.0", "provider": "test", "model": "test",
                "checked_at": "2026-12-17T00:00:00Z",
                "hook": {"status": "pass", "artifact_sha256": ["a" * 64]},
                "video": {"status": "pass", "artifact_sha256": ["b" * 64]}}
        self.assertEqual(live_evidence_errors(data), [])
        data["video"]["artifact_sha256"] = ["invalid"]
        self.assertTrue(live_evidence_errors(data))

    def test_incomplete_tasks_block_release(self):
        tasks = [{"id": "M5-01", "status": "blocked", "depends_on": [], "evidence": []},
                 {"id": "M5-02", "status": "done", "depends_on": ["M5-01"], "evidence": ["README.md"]}]
        self.assertEqual(len(task_gate(tasks, Path.cwd())), 2)
