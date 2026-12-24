"""Private JSON worker for model settings. Never print raw Hermes configuration."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.hermes_local import model_config


def main():
    try:
        action = sys.argv[1]
        if action == "read":
            result = model_config.read(ROOT)
        elif action == "apply":
            result = model_config.apply(ROOT, json.load(sys.stdin))
        elif action == "restore":
            result = model_config.restore(ROOT)
        else:
            raise ValueError("Tindakan tidak dikenal.")
        print(json.dumps({"ok": True, "models": result}))
        return 0
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
    except Exception:
        print(json.dumps({"ok": False, "error": "Konfigurasi gagal diproses. Periksa setup dan izin folder."}))
    return 1


if __name__ == "__main__":
    sys.exit(main())
