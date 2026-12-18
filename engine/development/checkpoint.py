"""Create a checkpoint draft from observed Git state."""
from datetime import datetime, timezone
from pathlib import Path
import re
from .worktrees import git


def checkpoint_draft(repo: Path, task: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}", task):
        raise ValueError("Invalid task ID")
    commit = git(repo, "rev-parse", "HEAD").stdout.decode().strip()
    branch = git(repo, "branch", "--show-current").stdout.decode().strip() or "(detached HEAD)"
    status = git(repo, "status", "--short", "--branch").stdout.decode("utf-8", errors="replace").strip()
    date = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return (f"# Checkpoint {task}\n\n## Identitas\n\n"
            f"- Task: {task}\n- Branch: {branch}\n- HEAD: {commit}\n"
            f"- Updated UTC: {date}\n- Status: draft\n\n"
            f"## Git status saat dibuat\n\n    {status.replace(chr(10), chr(10) + '    ')}\n\n"
            "## Perubahan\n\nBelum dicatat.\n\n"
            "## Verifikasi\n\nBelum dicatat. Tambahkan perintah, hasil dan commit terkait.\n\n"
            "## Blocker\n\nBelum diperiksa.\n\n"
            "## Langkah berikutnya\n\nBelum ditentukan.\n")
