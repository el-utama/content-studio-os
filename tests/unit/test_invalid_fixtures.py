import json
import unittest
from pathlib import Path
from engine.validation.schema import KINDS
from engine.validation.validate import validate

ROOT = Path(__file__).resolve().parents[1] / "fixtures" / "invalid"


class InvalidFixtureTests(unittest.TestCase):
    def test_rejected(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                data = json.loads((ROOT / f"{kind}.json").read_text("utf-8"))
                self.assertTrue(validate(kind, data, ROOT))
