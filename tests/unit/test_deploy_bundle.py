import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile

from engine.deploy.bundle import REQUIRED, build, digest
from engine.deploy.source import safe_path
from engine.deploy.verify import unpack, verified_contents


class BundleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.root = self.base / "repo"
        self.root.mkdir()
        for name in REQUIRED:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('[project]\nversion = "1.0.0rc1"\n' if name == "pyproject.toml" else name,
                            encoding="utf-8")
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "test")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def test_reproducible_and_uses_committed_files(self):
        (self.root / "README.md").write_text("uncommitted", encoding="utf-8")
        a, b = self.base / "a.zip", self.base / "b.zip"
        result = build(self.root, a)
        build(self.root, b)
        self.assertEqual(a.read_bytes(), b.read_bytes())
        manifest, files = verified_contents(a, result["sha256"])
        self.assertNotIn("README.md", files)
        self.assertEqual(manifest["commit"], result["commit"])
        target = self.base / "unpacked"
        unpack(a, target, digest(a.read_bytes()))
        self.assertTrue((target / "pyproject.toml").is_file())
        with self.assertRaises(FileExistsError):
            unpack(a, target)
        with self.assertRaises(FileExistsError):
            build(self.root, a)
        with self.assertRaises(ValueError):
            verified_contents(a, "0" * 64)

    def test_tampering_is_rejected_before_extraction(self):
        original, bad = self.base / "original.zip", self.base / "bad.zip"
        build(self.root, original)
        with zipfile.ZipFile(original) as src, zipfile.ZipFile(bad, "w") as dst:
            for entry in src.infolist():
                data = src.read(entry)
                if entry.filename.endswith("/pyproject.toml"):
                    data += b"# changed"
                dst.writestr(entry, data)
        target = self.base / "target"
        with self.assertRaises(ValueError):
            unpack(bad, target)
        self.assertFalse(target.exists())

    def test_unsafe_paths_and_tracked_secrets(self):
        for name in ("../x", "docs/../x", "docs/.env", "projects/private.json",
                     ".hermes-runtime/config.yaml", "docs/CON.txt", "docs/a.key",
                     "docs/node_modules/x", "docs/a\\b"):
            with self.subTest(name=name):
                self.assertFalse(safe_path(name))
        secret = self.root / "docs/.env"
        secret.parent.mkdir(exist_ok=True)
        secret.write_text("test", encoding="utf-8")
        self.git("add", "-f", "docs/.env")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "unsafe")
        with self.assertRaises(ValueError):
            build(self.root, self.base / "unsafe.zip")
