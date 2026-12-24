"""Windows desktop helpers and portable launcher behavior."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from engine.studio import windows_shortcut
from scripts import windows_launcher


class DesktopTests(unittest.TestCase):
    def test_runtime_rejects_other_python_versions(self):
        result = subprocess.CompletedProcess([], 0, '[ [3, 13], "python.exe" ]')
        with patch.object(windows_launcher.shutil, "which", return_value="python"), \
             patch.object(windows_launcher.subprocess, "run", return_value=result):
            self.assertIsNone(windows_launcher.python_runtime(Path("missing")))

    @unittest.skipUnless(os.name == "nt", "Windows launcher integration")
    def test_panel_handshake(self):
        if sys.version_info[:2] != (3, 14):
            self.skipTest("Studio requires Python 3.14")
        root = Path(__file__).resolve().parents[2]
        child, origin = windows_launcher.start_panel(root, sys.executable)
        try:
            self.assertTrue(origin.startswith("http://127.0.0.1:"))
        finally:
            child.terminate()
            child.wait(timeout=10)

    @unittest.skipUnless(os.name == "nt", "Windows shortcut integration")
    def test_shortcut_in_temporary_desktop(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "Studio with spaces"
            desktop = Path(temp) / "Desktop"
            root.mkdir()
            desktop.mkdir()
            (root / "Content Studio.exe").write_bytes(b"test target")
            windows_shortcut.create(root, desktop)
            link = desktop / "Content Studio.lnk"
            self.assertTrue(link.is_file())
            original = link.read_bytes()
            with self.assertRaises(ValueError):
                windows_shortcut.create(root, desktop)
            self.assertEqual(link.read_bytes(), original)

    def test_shortcut_requires_launcher(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                windows_shortcut.create(Path(temp))
