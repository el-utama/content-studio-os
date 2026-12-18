"""Inspect worktrees or print a proposed Git command without executing it."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.environment.runtime import require_python
from engine.development.worktrees import plan_worktree, worktree_list


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status")
    plan = sub.add_parser("plan")
    plan.add_argument("--task", required=True)
    plan.add_argument("--base", default="main")
    args = parser.parse_args()
    try:
        result = (worktree_list(args.repo) if args.command == "status"
                  else plan_worktree(args.repo, args.task, args.base))
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(str(exc), file=sys.stderr)
        if isinstance(exc, subprocess.CalledProcessError):
            print(exc.stderr.decode("utf-8", errors="replace"), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
