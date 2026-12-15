"""Supported Python runtime policy."""
import sys

REQUIRED = (3, 14)


def supported(version=None) -> bool:
    return tuple((version or sys.version_info)[:2]) == REQUIRED


def require_python() -> None:
    if not supported():
        actual = f"{sys.version_info.major}.{sys.version_info.minor}"
        raise SystemExit(f"Content Studio OS requires Python 3.14; found {actual}.")
