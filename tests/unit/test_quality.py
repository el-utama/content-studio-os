from copy import deepcopy
import unittest

from engine.quality.report import audit_report
from engine.quality.reviews import review_results, review_template
from engine.quality.revision import carry_review, next_attempt, record_attempt, review_changes
from engine.quality.normalize import needs_normalization


class QualityTests(unittest.TestCase):
    def setUp(self):
        self.script = {"project_id": "demo", "revision": 1,
                       "scenes": [{"id": "s1", "headline": "Hello"},
                                  {"id": "s2", "headline": "World"}]}
        self.template = review_template(self.script, "video-a", "script-a", True)

    def test_pending_never_ready(self):
        issues, pending = review_results(self.template, None)
        report = audit_report(self.script, {"issues": [], "metadata": {"audio_streams": 1}},
                              issues, pending)
        self.assertEqual(report["status"], "DRAFT")
        self.assertIn("global.audio", pending)

    def test_completed_review_and_failure(self):
        review = deepcopy(self.template)
        review["global"] = dict.fromkeys(review["global"], "pass")
        for key in review["scenes"]:
            review["scenes"][key] = dict.fromkeys(review["scenes"][key], "pass")
        issues, pending = review_results(self.template, review)
        self.assertEqual((issues, pending), ([], []))
        self.assertEqual(audit_report(self.script, {"issues": [], "metadata": {"audio_streams": 1}},
                                      issues, pending)["status"], "READY")
        review["scenes"]["s2"]["visual"] = "fail"
        self.assertEqual(review_results(self.template, review)[0][0]["scene_id"], "s2")

    def test_stale_and_invalid_review_rejected(self):
        review = deepcopy(self.template)
        review["video_sha256"] = "other"
        with self.assertRaises(ValueError):
            review_results(self.template, review)
        review = deepcopy(self.template)
        review["scenes"]["s1"]["visual"] = "maybe"
        with self.assertRaises(ValueError):
            review_results(self.template, review)

    def test_revision_invalidation(self):
        review = deepcopy(self.template)
        review["scenes"]["s1"]["visual"] = "pass"
        new = deepcopy(self.template)
        new["scene_hashes"]["s2"] = "changed"
        new["script_sha256"] = "script-b"
        self.assertEqual(review_changes(self.template, new)["recheck_scenes"], ["s2"])
        carried = carry_review(self.template, review, new)
        self.assertEqual(carried["scenes"]["s1"]["visual"], "pass")
        new["video_sha256"] = "video-b"
        self.assertEqual(review_changes(self.template, new)["recheck_scenes"], ["s1", "s2"])
        self.assertEqual(carry_review(self.template, review, new)["scenes"]["s1"]["visual"], "pending")

    def test_retry_limit(self):
        history = record_attempt([], "profile", "started")
        history = record_attempt(history, "profile", "blocked")
        self.assertIsNone(next_attempt(history, "profile"))
        with self.assertRaises(ValueError):
            record_attempt(history, "profile", "again")
        self.assertEqual(next_attempt(history, "other"), 1)

    def test_normalization_scope(self):
        good = {"width": 1080, "height": 1920, "codec": "h264", "container": "mov,mp4"}
        self.assertFalse(needs_normalization(good))
        self.assertTrue(needs_normalization({**good, "width": 720}))
