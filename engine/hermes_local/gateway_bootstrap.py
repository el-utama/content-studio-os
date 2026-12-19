"""Restricted child entry point for the opt-in, credential-free gateway smoke."""
import os
from pathlib import Path
import sys


def guard(event, args):
    if event in ("socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr") and args[0] not in (None, "localhost", "127.0.0.1", "::1"):
        raise RuntimeError("External DNS disabled")
    if event in ("socket.connect", "socket.sendto", "socket.sendmsg"):
        raise RuntimeError("Socket connections disabled")
    if event == "socket.bind":
        address = args[1]
        if isinstance(address, tuple) and address[0] not in ("localhost", "127.0.0.1", "::1"):
            raise RuntimeError("Non-loopback bind disabled")
    if event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.fork"):
        raise RuntimeError("Child processes disabled")
    if event == "os.kill" and args[0] != os.getpid() and args[1] != 0:
        raise RuntimeError("Signals to other processes disabled")


def main():
    args = sys.argv[1:]
    if args not in (["config", "path"], ["config", "env-path"],
                    ["gateway", "run", "--no-supervise"]):
        raise SystemExit("Unsupported smoke command")
    sys.addaudithook(guard)
    sys.argv = ["hermes", *args]
    from hermes_cli.main import main as hermes_main
    hermes_main()


if __name__ == "__main__":
    main()
