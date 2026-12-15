import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class CliTests(unittest.TestCase):
    def test_validate_cli(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/validate.py"),
                                 "script", str(ROOT / "tests/fixtures/script.json")],
                                capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)["valid"])

    def test_hermes_skill_frontmatter(self):
        for path in (ROOT / "skills").rglob("SKILL.md"):
            text = path.read_text("utf-8")
            self.assertTrue(text.startswith("---\n"))
            self.assertIn(f"name: {path.parent.name}\n", text)
            self.assertIn("description:", text.split("---", 2)[1])
