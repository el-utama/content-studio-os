import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from engine.quality.fingerprints import file_hash
from engine.quality.reviews import review_template
from engine.release.gate import MODELS, live_evidence_errors, task_gate

ROOT = Path(__file__).resolve().parents[2]


class ReleaseGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = {"schema_version": "2.0", "runs": {}}
        script = json.loads((ROOT / "tests/fixtures/script.json").read_text("utf-8"))
        for role, (provider, model) in MODELS.items():
            folder = self.root / "projects" / role
            folder.mkdir(parents=True)

            def write(name, value):
                path = folder / name
                if isinstance(value, bytes):
                    path.write_bytes(value)
                else:
                    path.write_text(json.dumps(value), encoding="utf-8")
                return path

            def ref(path):
                return {"path": path.relative_to(self.root).as_posix(), "sha256": file_hash(path)}

            hooks = write("hooks.json", {"hooks": ["One", "Two", "Three", "Four", "Five"]})
            hook_review = write("hooks-review.json", {
                "reviewer": "tester", "reviewed_at": "2026-12-19T02:00:00Z",
                "artifact_sha256": file_hash(hooks),
                "checks": {"editorial": "pass", "distinct": "pass", "accuracy": "pass"}})
            script_path = write("script.json", script)
            video = write("video.mp4", role.encode())
            review = review_template(script, file_hash(video), file_hash(script_path), False)
            review.update(reviewer="tester", reviewed_at="2026-12-19T02:00:00Z")
            review["global"] = {k: "pass" for k in review["global"]}
            review["scenes"] = {s: {k: "pass" for k in checks} for s, checks in review["scenes"].items()}
            video_review = write("video-review.json", review)
            self.data["runs"][role] = {
                "mode": "live", "provider": provider, "model": model,
                "hermes_version": "0.19.0", "session_ref": role + "-session",
                "checked_at": "2026-12-19T01:00:00Z",
                "hook": {"artifact": ref(hooks), "review": ref(hook_review)},
                "video": {"script": ref(script_path), "artifact": ref(video), "review": ref(video_review)}}
        self.measure = patch("engine.release.reviews.measure", return_value={
            "issues": [], "metadata": {"audio_streams": 0}})
        self.measure.start()
        self.addCleanup(self.measure.stop)

    def errors(self, data=None):
        return live_evidence_errors(self.data if data is None else data, self.root)

    def test_valid_evidence(self):
        self.assertEqual(self.errors(), [])

    def test_missing_and_wrong_runs(self):
        self.assertTrue(live_evidence_errors(None, self.root))
        data = copy.deepcopy(self.data)
        del data["runs"]["fallback"]
        self.assertTrue(self.errors(data))
        for field, value in (("mode", "fixture"), ("model", "other"), ("provider", "other"),
                             ("checked_at", "2026-12-19T01:00:00"), ("session_ref", "")):
            data = copy.deepcopy(self.data)
            data["runs"]["primary"][field] = value
            with self.subTest(field=field):
                self.assertTrue(self.errors(data))

    def test_tampering_and_path_escape(self):
        path = self.root / "projects/primary/video.mp4"
        path.write_bytes(b"changed")
        self.assertTrue(self.errors())
        for name in ("../video.mp4", "/tmp/video.mp4", "projects/../video.mp4", "C:\\video.mp4"):
            data = copy.deepcopy(self.data)
            data["runs"]["primary"]["video"]["artifact"]["path"] = name
            with self.subTest(path=name):
                self.assertTrue(self.errors(data))

    def test_pending_and_stale_reviews(self):
        run = self.data["runs"]["primary"]
        ref = run["video"]["review"]
        path = self.root / ref["path"]
        review = json.loads(path.read_text("utf-8"))
        review["scenes"]["s1"]["timing"] = "pending"
        path.write_text(json.dumps(review), encoding="utf-8")
        ref["sha256"] = file_hash(path)
        self.assertTrue(self.errors())
        review["scenes"]["s1"]["timing"] = "pass"
        review["video_sha256"] = "a" * 64
        path.write_text(json.dumps(review), encoding="utf-8")
        ref["sha256"] = file_hash(path)
        self.assertTrue(self.errors())

    def test_automated_video_blocker(self):
        with patch("engine.release.reviews.measure", return_value={
                "issues": [{"severity": "blocker"}], "metadata": {"audio_streams": 0}}):
            self.assertTrue(self.errors())

    def test_duplicate_hooks(self):
        ref = self.data["runs"]["primary"]["hook"]["artifact"]
        path = self.root / ref["path"]
        path.write_text(json.dumps({"hooks": ["A", " a ", "B", "C", "D"]}), encoding="utf-8")
        ref["sha256"] = file_hash(path)
        self.assertTrue(any("distinct" in error for error in self.errors()))

    def test_incomplete_tasks_block_release(self):
        tasks = [{"id": "M5-01", "milestone": "M5", "status": "blocked", "depends_on": [], "evidence": []},
                 {"id": "M5-02", "milestone": "M5", "status": "done", "depends_on": ["M5-01"], "evidence": ["missing"]}]
        blockers = task_gate(tasks, self.root)
        self.assertTrue(any("M5-01" in b for b in blockers))
        self.assertTrue(any("M8" in b for b in blockers))
        self.assertTrue(any("M5-02" in b for b in blockers))
