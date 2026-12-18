"""Check worktree planning and checkpoint drafts against a temporary Git repo."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from engine.development.checkpoint import checkpoint_draft
from engine.development.worktrees import plan_worktree, worktree_list

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(shutil.which("git"), "Git is required")
class WorktreeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name) / "repo"
        self.repo.mkdir()
        self.git("init")
        self.git("symbolic-ref", "HEAD", "refs/heads/main")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "--allow-empty", "--no-verify", "-m", "initial")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], check=True,
                              capture_output=True, text=True)

    def test_plan_and_existing_worktree(self):
        plan = plan_worktree(self.repo, "M7-01")
        self.assertEqual(len(worktree_list(self.repo)), 1)
        self.assertFalse(Path(plan["path"]).exists())
        subprocess.run(plan["argv"], check=True, capture_output=True)
        self.assertEqual(len(worktree_list(self.repo)), 2)
        with self.assertRaises(ValueError):
            plan_worktree(self.repo, "M7-01")
        self.git("worktree", "remove", plan["path"])

    def test_invalid_inputs_and_checkpoint(self):
        for task in ("../escape", "-flag", "", "a/b"):
            with self.assertRaises(ValueError):
                plan_worktree(self.repo, task)
        with self.assertRaises(ValueError):
            plan_worktree(self.repo, "M7-01", "--help")
        draft = checkpoint_draft(self.repo, "M7-01")
        self.assertIn("Branch: main", draft)
        self.assertIn(self.git("rev-parse", "HEAD").stdout.strip(), draft)
        self.assertIn("Belum dicatat", draft)


class FlowDocsTests(unittest.TestCase):
    def test_diagrams_and_checkpoint_template(self):
        flows = (ROOT / "docs/architecture/flows.md").read_text("utf-8")
        self.assertEqual(flows.count(chr(96) * 3 + "mermaid"), 3)
        self.assertEqual(flows.count("flowchart TD"), 3)
        template = (ROOT / "docs/tracking/checkpoints/TEMPLATE.md").read_text("utf-8")
        for heading in ("Identitas", "Verifikasi", "Blocker", "Langkah berikutnya"):
            self.assertIn("## " + heading, template)
