"""Audit a smoke render and write a portable CI evidence report."""
import argparse
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.quality.probe import run_tool


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("render_directory", type=Path)
    args = parser.parse_args()
    directory = args.render_directory.resolve()
    audit_dir = directory / "audit"
    result = subprocess.run([sys.executable, str(ROOT / "scripts/audit_video.py"),
                             str(ROOT / "tests/fixtures/m3/video.json"),
                             str(directory / "preview.mp4"), str(audit_dir)], check=False)
    if result.returncode != 2 or not (audit_dir / "audit.json").is_file():
        raise RuntimeError("Expected an unreviewed audit")
    report = json.loads((audit_dir / "audit.json").read_text("utf-8"))
    measurements = json.loads((audit_dir / "measurements.json").read_text("utf-8"))
    if report["status"] != "DRAFT" or report["issues"] or len(measurements["frames"]) != 8:
        raise RuntimeError("Smoke render failed automated audit")
    data = {"status": "pass", "system": platform.system(), "release": platform.release(),
            "python": platform.python_version(),
            "node": run_tool("node", ["--version"]).decode().strip(),
            "ffmpeg": run_tool("ffmpeg", ["-version"]).decode().splitlines()[0],
            "hyperframes": json.loads((ROOT / "renderers/hyperframes/package.json")
                                      .read_text("utf-8"))["dependencies"]["hyperframes"],
            "metadata": measurements["metadata"], "sampled_scenes": len(measurements["frames"]),
            "manual_review": "pending"}
    (directory / "portability.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
