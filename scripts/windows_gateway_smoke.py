"""Exercise managed real Hermes gateways on Windows with disposable homes."""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.hermes_local.home import initialize_home
from engine.studio import control


def smoke(hermes):
    if os.name != "nt":
        raise ValueError("Windows diperlukan.")
    with tempfile.TemporaryDirectory(prefix="studio-native-") as temp:
        base = Path(temp)
        user = base / "user"
        old = user / ".hermes"
        old.mkdir(parents=True)
        sentinel = old / "sentinel"
        sentinel.write_text("unchanged", encoding="utf-8")
        roots = []
        for name in ("studio-a", "studio-b"):
            root = base / name
            root.mkdir()
            for folder in ("engine", "scripts", "skills"):
                shutil.copytree(ROOT / folder, root / folder,
                                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            initialize_home(root)
            roots.append(root)
        with patch.dict(os.environ, {"HOME": str(user), "USERPROFILE": str(user)}):
            try:
                for root in roots:
                    state = control.start(root, str(hermes), [])
                    if not state.get("gateway_ready"):
                        raise RuntimeError("Gateway native belum siap. Periksa log uji.")
                states = [control.status(root) for root in roots]
                if not all(s.get("gateway_ready") for s in states):
                    raise RuntimeError("Gateway terisolasi tidak siap.")
                if states[0]["gateway_pid"] == states[1]["gateway_pid"]:
                    raise RuntimeError("PID gateway harus berbeda.")
            except Exception:
                if os.environ.get("GITHUB_ACTIONS") == "true":
                    for root in roots:
                        for log in (root / ".studio-runtime").glob("gateway-*.log"):
                            print(log.read_text("utf-8", errors="replace")[-4000:], file=sys.stderr)
                raise
            finally:
                for root in roots:
                    control.stop(root)
            if sentinel.read_text("utf-8") != "unchanged" or list(old.iterdir()) != [sentinel]:
                raise RuntimeError("Home Hermes default berubah.")
        return {"status": "pass", "gateways": 2, "default_home_unchanged": True,
                "live_provider_tested": False}


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hermes", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(smoke(args.hermes.absolute()), indent=2))
    except (OSError, ValueError, RuntimeError) as exc:
        print("Windows gateway smoke failed: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
