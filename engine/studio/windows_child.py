"""Start the gateway only after the supervisor assigns this process to its job."""
import os
import subprocess
import sys


def main():
    if os.name != "nt" or len(sys.argv) < 2:
        return 1
    if sys.stdin.buffer.readline() != b"start\n":
        return 1
    return subprocess.run(sys.argv[1:], stdin=subprocess.DEVNULL,
                          creationflags=subprocess.CREATE_NO_WINDOW, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
