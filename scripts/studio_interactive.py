"""Run a verified Hermes action in a Windows console without a shell."""
import os
import subprocess
import sys


def main():
    if os.name != "nt" or len(sys.argv) != 3 or sys.argv[2] not in ("model", "chat"):
        return 1
    try:
        with open("CONIN$", "r", encoding="utf-8", errors="replace") as stdin, \
             open("CONOUT$", "w", encoding="utf-8", errors="replace", buffering=1) as stdout:
            code = subprocess.run([sys.argv[1], sys.argv[2]], stdin=stdin, stdout=stdout,
                                  stderr=stdout, check=False).returncode
            if code:
                print("Hermes berhenti dengan kode " + str(code) + ".", file=stdout, flush=True)
                print("Tekan Enter untuk menutup jendela.", file=stdout, flush=True)
                stdin.readline()
            return code
    except OSError:
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
