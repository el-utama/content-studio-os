"""Launch Hermes with the dedicated Content Studio home."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.hermes_local.home import initialize_home, verify_home, verify_gateway_home
from engine.hermes_local.ports import check_ports
from engine.hermes_local.process import executable, isolated_env, verify_config_paths, run


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hermes", default="hermes", help="Hermes executable or path")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "check", "chat", "model"):
        sub.add_parser(name)
    skills = sub.add_parser("skills")
    skills.add_argument("action", choices=["list"])
    project = sub.add_parser("project")
    project.add_argument("action", choices=["create", "show", "list"])
    gateway = sub.add_parser("gateway")
    actions = gateway.add_subparsers(dest="action", required=True)
    actions.add_parser("status")
    start = actions.add_parser("run")
    ports = start.add_mutually_exclusive_group(required=True)
    ports.add_argument("--port", type=int, action="append", help="Configured TCP listener; repeat as needed")
    ports.add_argument("--no-tcp", action="store_true", help="No TCP listeners configured")
    args = parser.parse_args()
    try:
        if args.command == "init":
            home = initialize_home(ROOT)
            print(json.dumps({"home": str(home), "status": "initialized"}, indent=2))
            return 0
        home = verify_home(ROOT)
        command = executable(args.hermes)
        verify_config_paths(command, ROOT, home, isolated_env(home))
        if args.command == "check":
            print(json.dumps({"home": str(home), "config_paths": "verified",
                              "gateway": "not started", "bot_tokens": "not checked"}, indent=2))
            return 0
        if args.command == "gateway":
            if args.action == "run":
                verify_gateway_home(ROOT, home)
                check_ports(args.port or [])
            forwarded = ["gateway", args.action]
            if args.action == "run":
                forwarded.append("--no-supervise")
        elif args.command == "skills":
            forwarded = ["skills", args.action]
        elif args.command == "project":
            forwarded = ["project", args.action]
            if args.action == "create":
                forwarded += ["Content Studio OS", "--slug", "content-studio-os",
                              "--primary", str(ROOT), "--use"]
            elif args.action == "show":
                forwarded.append("content-studio-os")
        else:
            forwarded = [args.command]
        return run(command, forwarded, ROOT, home)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
