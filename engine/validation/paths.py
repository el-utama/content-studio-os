"""Portable artifact paths confined to a project directory."""
from pathlib import Path, PurePosixPath, PureWindowsPath


def resolve_artifact(root: Path, value: str) -> Path:
    if not isinstance(value, str) or not value or "\\" in value:
        raise ValueError("Use a nonempty relative path with forward slashes")
    posix = PurePosixPath(value)
    windows = PureWindowsPath(value)
    if posix.is_absolute() or windows.is_absolute() or windows.drive:
        raise ValueError("Absolute paths are not allowed")
    if ".." in posix.parts or value == ".":
        raise ValueError("Path traversal is not allowed")
    base = root.resolve()
    target = (base / value).resolve()
    if not target.is_relative_to(base):
        raise ValueError("Path escapes the project directory")
    return target
