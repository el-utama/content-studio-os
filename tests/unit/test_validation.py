import json
import tempfile
import unittest
from pathlib import Path

from engine.validation.paths import resolve_artifact
from engine.validation.validate import validate
from engine.validation.schema import KINDS

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def fixture(kind):
    return json.loads((FIXTURES / f"{kind}.json").read_text("utf-8"))


class ValidationTests(unittest.TestCase):
    def test_valid_examples(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                self.assertEqual(validate(kind, fixture(kind), FIXTURES), [])

    def test_required_field(self):
        data = fixture("brief")
        del data["topic"]
        self.assertTrue(validate("brief", data, FIXTURES))

    def test_timeline_and_accents(self):
        data = fixture("script")
        data["scenes"][0]["start"] = 1
        data["scenes"][0]["accents"] = ["absent"]
        self.assertEqual(len(validate("script", data, FIXTURES)), 2)

    def test_duplicate_and_payoff(self):
        data = fixture("script")
        data["scenes"].append(dict(data["scenes"][0]))
        data["payoff_scene"] = "missing"
        self.assertTrue(any("unique" in x for x in validate("script", data, FIXTURES)))
        self.assertTrue(any("payoff" in x for x in validate("script", data, FIXTURES)))

    def test_duration_and_claims(self):
        data = fixture("script")
        data["duration_seconds"] = 10
        data["claim_evidence_map"] = [{"claim":"A", "evidence_ids":[], "unverified":False}]
        self.assertEqual(len(validate("script", data, FIXTURES)), 2)

    def test_static_has_no_required_duration(self):
        data = fixture("script")
        data["format"] = "carousel"
        data["duration_seconds"] = None
        data["scenes"][0].update(start=None, end=None)
        self.assertFalse(validate("script", data, FIXTURES))

    def test_ready_requires_verified_checks(self):
        data = fixture("audit")
        data["status"] = "READY"
        self.assertTrue(validate("audit", data, FIXTURES))

    def test_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for value in ("../escape", "/tmp/file", "C:/file", "a\\b"):
                with self.subTest(value=value), self.assertRaises(ValueError):
                    resolve_artifact(root, value)
            self.assertEqual(resolve_artifact(root, "source/a.html"),
                             (root / "source/a.html").resolve())

    def test_paths_with_unnormalized_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            alias = root / "unused" / ".."
            self.assertEqual(resolve_artifact(alias, "source/a.html"),
                             (root / "source/a.html").resolve())

    def test_symlink_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root, outside = base / "project", base / "outside"
            root.mkdir()
            outside.mkdir()
            try:
                (root / "link").symlink_to(outside, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("Directory symlinks unavailable")
            with self.assertRaises(ValueError):
                resolve_artifact(root, "link/file.html")

    def test_evidence_timestamp(self):
        data = fixture("evidence")
        data["checked_at"] = "yesterday"
        self.assertTrue(validate("evidence", data, FIXTURES))
