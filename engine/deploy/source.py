"""Read release inputs from the committed Git tree only."""
from pathlib import Path, PurePosixPath
import subprocess

ROOT_FILES = {".gitignore", ".hermes.md", ".nvmrc", ".python-version", "AGENTS.md",
              "README.md", "pyproject.toml", "requirements.lock", "Content Studio.pyw"}
DIRECTORIES = {".github", "config", "docs", "engine", "examples", "renderers",
               "schemas", "scripts", "skills", "templates", "tests"}
FORBIDDEN = {".git", ".hermes-runtime", ".studio-runtime", ".venv", "node_modules", "__pycache__", ".cache"}


def safe_path(name: str) -> bool:
    path = PurePosixPath(name)
    parts = name.split("/")
    if not name or path.is_absolute() or any(c in name for c in '\\:<>"|?*'):
        return False
    if any(part in ("", ".", "..") or part.casefold() in FORBIDDEN or
           part.endswith((".", " ")) or any(ord(c) < 32 for c in part) or
           part.split(".")[0].upper() in {"CON", "PRN", "AUX", "NUL",
                                         *(f"COM{i}" for i in range(1, 10)),
                                         *(f"LPT{i}" for i in range(1, 10))} for part in parts):
        return False
    if any(part.casefold().startswith(".env") for part in parts):
        return False
    if path.suffix.lower() in {".pem", ".key", ".p12", ".pfx", ".pyc"}:
        return False
    return (name in ROOT_FILES or
            (len(parts) > 1 and parts[0] in DIRECTORIES) or name == "projects/.gitkeep")


def git(root, *args) -> bytes:
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def committed_files(root) -> tuple[str, dict[str, bytes]]:
    if Path(git(root, "rev-parse", "--show-toplevel").decode().strip()).resolve() != root.resolve():
        raise ValueError("Bundle build requires the repository root")
    commit = git(root, "rev-parse", "HEAD").decode().strip()
    entries = git(root, "ls-tree", "-rz", "--full-tree", commit).split(b"\0")
    files = {}
    folded = set()
    for entry in filter(None, entries):
        header, raw_name = entry.split(b"\t", 1)
        mode, kind, oid = header.decode("ascii").split()
        name = raw_name.decode("utf-8")
        if not safe_path(name) or mode not in ("100644", "100755") or kind != "blob":
            raise ValueError(f"Unexpected or unsafe tracked release input: {name}")
        if name.casefold() in folded:
            raise ValueError(f"Case-insensitive path collision: {name}")
        folded.add(name.casefold())
        files[name] = git(root, "cat-file", "blob", oid)
    return commit, files
