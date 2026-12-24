"""Hide child console windows when launched from the visual panel."""
import os
import subprocess


def window_flags():
    if os.name == "nt" and os.environ.get("STUDIO_BACKGROUND") == "1":
        return subprocess.CREATE_NO_WINDOW
    return 0
