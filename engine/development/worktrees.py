"""Read Git worktree state and propose isolated branches without changing Git."""
import os
from pathlib import Path
import re
import subprocess


def git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=check)


def worktree_list(repo: Path) -> list[dict]:
    raw = git(repo, "worktree", "list", "--porcelain", "-z").stdout
    records = []
    record = {}
    for field in raw.split(b"\0"):
        if not field:
            if record:
                records.append(record)
                record = {}
            continue
        key, _, value = os.fsdecode(field).partition(" ")
        record[key] = value if value else True
    if record:
        records.append(record)
    return records


def plan_worktree(repo: Path, task: str, base: str = "main") -> dict:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}", task):
        raise ValueError("Task must contain 1–48 letters, digits, hyphens or underscores")
    if not base or base.startswith("-") or "\0" in base:
        raise ValueError("Invalid base ref")
    top = Path(os.fsdecode(git(repo, "rev-parse", "--show-toplevel").stdout).strip()).resolve()
    commit = git(top, "rev-parse", "--verify", "--end-of-options", base + "^{commit}").stdout.decode().strip()
    branch = "work/" + task.lower()
    target = top.parent / (top.name + "-worktrees") / task.lower()
    if target.exists():
        raise ValueError("Target path already exists")
    if git(top, "show-ref", "--verify", "--quiet", "refs/heads/" + branch, check=False).returncode == 0:
        raise ValueError("Branch already exists")
    return {
        "task": task, "base_commit": commit, "branch": branch, "path": str(target),
        "argv": ["git", "-C", str(top), "worktree", "add", "-b", branch, str(target), commit],
    }
