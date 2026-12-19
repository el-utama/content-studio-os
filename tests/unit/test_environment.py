import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from engine.environment.doctor import executable
from engine.environment.setup import prepare


class EnvironmentTests(unittest.TestCase):
    def test_missing_tool(self):
        with patch("shutil.which", return_value=None):
            self.assertFalse(executable("missing")["available"])

    def test_setup_is_opt_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            prepare(root, False, False)
            self.assertFalse((root / ".venv").exists())
            with self.assertRaises(ValueError):
                prepare(root, False, True)

