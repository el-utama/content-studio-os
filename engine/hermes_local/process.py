"""Run Hermes with a narrowly scoped environment and verify its config paths."""
import os
from pathlib import Path
import shutil
import subprocess
from engine.environment.background import window_flags

# Exclude inherited Hermes/provider/bot credentials and routing overrides.
PASSTHROUGH = {
    "PATH", "HOME", "USERPROFILE", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT",
    "TEMP", "TMP", "TMPDIR", "LANG", "LC_ALL", "LC_CTYPE", "TERM", "COLORTERM",
    "USER", "LOGNAME", "APPDATA", "LOCALAPPDATA", "PROGRAMDATA", "HOMEDRIVE",
    "HOMEPATH", "SSL_CERT_FILE", "SSL_CERT_DIR", "REQUESTS_CA_BUNDLE",
    "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY",
    "DISPLAY", "WAYLAND_DISPLAY", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS",
}


def isolated_env(home: Path) -> dict[str, str]:
    env = {key: value for key, value in os.environ.items() if key.upper() in PASSTHROUGH}
    env.update(HERMES_HOME=str(home), PYTHONUTF8="1", NO_COLOR="1")
    return env


def executable(command: str) -> str:
    found = shutil.which(command)
    if not found:
        raise ValueError("Hermes executable not found. Supply --hermes PATH.")
    return found


def verify_config_paths(command: str, root: Path, home: Path, env: dict) -> None:
    for verb, filename in (("path", "config.yaml"), ("env-path", ".env")):
        result = subprocess.run([command, "config", verb], cwd=root, env=env,
                                capture_output=True, text=True, encoding="utf-8",
                                timeout=30, check=False, creationflags=window_flags())
        if result.returncode:
            raise ValueError("Hermes config path probe failed; check the executable and version")
        reported = result.stdout.strip()
        if not reported or "\n" in reported or Path(reported).resolve() != (home / filename).resolve():
            raise ValueError("Hermes did not report the dedicated config paths. Launch blocked.")


def run(command: str, args: list[str], root: Path, home: Path) -> int:
    return subprocess.run([command, *args], cwd=root, env=isolated_env(home),
                          check=False, creationflags=window_flags()).returncode
