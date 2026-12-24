"""Unified Content Studio command line."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.environment.background import window_flags
from engine.studio import control
from engine.studio.recovery import recover


def project_python():
    candidate = ROOT / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    return str(candidate) if candidate.is_file() else sys.executable


def invoke(script, *args):
    return subprocess.run([project_python(), str(ROOT / "scripts" / script), *args],
                          cwd=ROOT, check=False, creationflags=window_flags()).returncode


def show(data):
    print(json.dumps(data, indent=2, ensure_ascii=False))


def add_start(parser):
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--port", type=int, action="append",
                       help="Configured TCP listener, repeat for each port")
    group.add_argument("--no-tcp", action="store_true", help="No TCP listeners configured")


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hermes", default="hermes", help="Hermes executable or path")
    sub = parser.add_subparsers(dest="command", required=True)
    setup = sub.add_parser("setup")
    setup.add_argument("--renderer", action="store_true", help="Also install renderer and browser")
    for name in ("doctor", "check", "stop", "status", "chat", "test", "recover"):
        sub.add_parser(name)
    add_start(sub.add_parser("start"))
    hermes = sub.add_parser("hermes").add_subparsers(dest="action", required=True)
    add_start(hermes.add_parser("start"))
    for name in ("stop", "status", "chat", "check"):
        hermes.add_parser(name)
    for name in ("render", "produce", "validate", "bundle"):
        command = sub.add_parser(name, help=f"Forward arguments to {name} tool")
        command.add_argument("arguments", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.action if args.command == "hermes" else args.command
    try:
        if command == "setup":
            result = invoke("setup.py", "--create-venv", "--install")
            if result:
                return result
            result = invoke("hermes_local.py", "init")
            if result:
                return result
            return invoke("setup_renderer.py", "--browser") if args.renderer else 0
        if command == "doctor":
            return invoke("doctor.py")
        if command == "check":
            result = invoke("check_structure.py")
            return result or invoke("hermes_local.py", "--hermes", args.hermes, "check")
        if command == "test":
            return subprocess.run([project_python(), "-m", "unittest", "discover", "-s", "tests"],
                                  cwd=ROOT, check=False, creationflags=window_flags()).returncode
        if command == "chat":
            return invoke("hermes_local.py", "--hermes", args.hermes, "chat")
        if command == "start":
            show(control.start(ROOT, args.hermes, args.port or []))
        elif command == "stop":
            show(control.stop(ROOT))
        elif command == "status":
            show(control.status(ROOT))
        elif command == "recover":
            show(recover(ROOT))
        elif command == "render":
            return invoke("produce.py", "render", *args.arguments)
        elif command in ("produce", "validate"):
            return invoke(command + ".py", *args.arguments)
        elif command == "bundle":
            return invoke("bundle.py", *args.arguments)
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Studio: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
