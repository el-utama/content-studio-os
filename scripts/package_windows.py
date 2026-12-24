"""Package a Windows launcher with the verified committed Studio source."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.deploy.bundle import build
from engine.deploy.verify import unpack


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def package(root, launcher, output):
    if not launcher.is_file():
        raise ValueError("Windows launcher is missing")
    if output.exists() or output.with_suffix(output.suffix + ".sha256").exists():
        raise ValueError("Output already exists")
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        source = temp / "source.zip"
        info = build(root, source)
        folder = temp / "Content Studio"
        unpack(source, folder, info["sha256"])
        import shutil
        shutil.copyfile(launcher, folder / "Content Studio.exe")
        manifest = {"schema_version": 1, "source_commit": info["commit"],
                    "launcher_sha256": sha256(launcher)}
        (folder / "windows-launcher.json").write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(folder.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(temp).as_posix())
    output.with_suffix(output.suffix + ".sha256").write_text(
        sha256(output) + "  " + output.name + "\n", encoding="ascii")


def smoke(output):
    if os.name != "nt":
        raise ValueError("Windows smoke test requires Windows")
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        with zipfile.ZipFile(output) as archive:
            archive.extractall(temp)
        folder = temp / "Content Studio"
        manifest = json.loads((folder / "windows-launcher.json").read_text("utf-8"))
        exe = folder / "Content Studio.exe"
        if sha256(exe) != manifest["launcher_sha256"]:
            raise ValueError("Launcher checksum mismatch")
        report = temp / "smoke.json"
        subprocess.run([str(exe), "--smoke", str(report)], check=True, timeout=90)
        if json.loads(report.read_text("utf-8"))["status"] != "pass":
            raise ValueError("Launcher smoke test failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--launcher", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Build Windows packages on Windows")
    package(ROOT, args.launcher.resolve(), args.output.resolve())
    if args.smoke:
        smoke(args.output.resolve())


if __name__ == "__main__":
    main()
