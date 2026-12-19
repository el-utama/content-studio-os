"""Exercise two real Hermes gateways in disposable, network-denied homes."""
from contextlib import ExitStack
import json
from pathlib import Path
import subprocess
import tempfile
import time
from .home import initialize_home, verify_home, verify_gateway_home
from .process import isolated_env

BOOTSTRAP = Path(__file__).with_name("gateway_bootstrap.py")


def wait_running(process, home: Path, timeout: float) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline and process.poll() is None:
        try:
            state = json.loads((home / "gateway_state.json").read_text("utf-8"))
        except (OSError, ValueError):
            state = {}
        if state.get("gateway_state") == "running" and state.get("pid") == process.pid:
            if state.get("platforms"):
                raise RuntimeError("Unexpected messaging platforms in smoke gateway")
            return state
        time.sleep(0.2)
    raise RuntimeError("Controlled Hermes gateway did not reach running state")


def stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=10)


def smoke(hermes_python: Path, timeout: float = 45) -> dict:
    # Preserve the venv executable path rather than resolving its symlink.
    python = str(hermes_python.absolute())
    with tempfile.TemporaryDirectory(prefix="studio-gateway-smoke-") as tmp:
        base = Path(tmp)
        user = base / "user"
        old = user / ".hermes"
        old.mkdir(parents=True)
        sentinel = old / "sentinel"
        sentinel.write_text("unchanged", encoding="utf-8")
        with ExitStack() as stack:
            running = []
            for name in ("studio-a", "studio-b"):
                repo = base / name
                repo.mkdir()
                (repo / "skills").mkdir()
                home = initialize_home(repo)
                verify_home(repo)
                verify_gateway_home(repo, home)
                env = isolated_env(home)
                for key in ("HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "APPDATA", "LOCALAPPDATA",
                            "DISPLAY", "WAYLAND_DISPLAY", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS"):
                    env.pop(key, None)
                env.update(HOME=str(user), USERPROFILE=str(user))
                for verb, expected in (("path", "config.yaml"), ("env-path", ".env")):
                    result = subprocess.run([python, str(BOOTSTRAP), "config", verb], cwd=repo,
                                            env=env, capture_output=True, text=True, encoding="utf-8",
                                            timeout=timeout, check=False)
                    if result.returncode or Path(result.stdout.strip()).resolve() != (home / expected).resolve():
                        raise RuntimeError("Hermes config path probe failed")
                log = stack.enter_context((base / f"{name}.log").open("wb"))
                process = subprocess.Popen([python, str(BOOTSTRAP), "gateway", "run", "--no-supervise"],
                                           cwd=repo, env=env, stdout=log, stderr=log)
                stack.callback(stop, process)
                wait_running(process, home, timeout)
                running.append((process, home))
            if len({p.pid for p, _ in running}) != 2 or any(p.poll() is not None for p, _ in running):
                raise RuntimeError("Separate gateways are not both running")
            for process, home in running:
                wait_running(process, home, timeout)
            if sentinel.read_text("utf-8") != "unchanged" or list(old.iterdir()) != [sentinel]:
                raise RuntimeError("Default Hermes home changed")
        if sentinel.read_text("utf-8") != "unchanged" or list(old.iterdir()) != [sentinel]:
            raise RuntimeError("Default Hermes home changed during shutdown")
        return {"status": "pass", "scope": "two real Hermes gateways in disposable homes",
                "default_home_unchanged": True, "separate_gateway_processes": 2,
                "messaging_platforms": 0, "external_connections": "denied by Python audit hook",
                "live_provider_tested": False}
