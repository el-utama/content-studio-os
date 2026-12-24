"""Install the experimental Hermes test runtime in a fresh Windows CI venv."""
from importlib.metadata import distribution
import os
import subprocess
import sys


def pip(*args):
    subprocess.run([sys.executable, "-m", "pip", *args], check=True)


def main():
    if (os.environ.get("GITHUB_ACTIONS") != "true" or os.name != "nt"
            or sys.version_info[:2] != (3, 14) or sys.prefix == sys.base_prefix):
        raise SystemExit("Use a fresh Windows Python 3.14 virtual environment.")
    # Hermes 0.19 excludes Python 3.14 and pywinpty 3 in its metadata.
    # Override only in this disposable CI environment and test the result.
    pip("install", "packaging==26.0")
    pip("install", "--no-deps", "--ignore-requires-python", "hermes-agent==0.19.0")
    from packaging.requirements import Requirement
    requirements = []
    for item in distribution("hermes-agent").requires or []:
        req = Requirement(item)
        if req.marker and not req.marker.evaluate({"extra": ""}):
            continue
        if req.name.lower().replace("_", "-") == "pywinpty":
            continue
        req.marker = None
        requirements.append(str(req))
    pip("install", *requirements, "pywinpty==3.0.5")
    return 0


if __name__ == "__main__":
    sys.exit(main())
