"""Deterministic fixture actions for the Hermes integration smoke test."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.validation.validate import validate


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("hook", "video"))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to((ROOT / "projects").resolve()):
        parser.error("Output must be inside projects/")
    output.mkdir(parents=True, exist_ok=False)
    if args.mode == "hook":
        hooks = ["Cek label dulu sebelum memakai produk.",
                 "Sudah baca petunjuk di kemasannya?",
                 "Satu kebiasaan sebelum memakai produk.",
                 "Labelnya terbaca jelas? Periksa dulu.",
                 "Mulai dari kemasan sebelum mulai bekerja."]
        (output / "hooks.json").write_text(json.dumps({"hooks": hooks}, ensure_ascii=False),
                                           encoding="utf-8")
    else:
        script = json.loads((ROOT / "tests/fixtures/m3/video.json").read_text("utf-8"))
        errors = validate("script", script, ROOT)
        if errors:
            raise ValueError(errors)
        subprocess.run([sys.executable, str(ROOT / "scripts/render_smoke.py"),
                        "--keep", str(output / "render")], check=True)
        audit = subprocess.run([sys.executable, str(ROOT / "scripts/audit_video.py"),
                                str(ROOT / "tests/fixtures/m3/video.json"),
                                str(output / "render/preview.mp4"), str(output / "audit")])
        if audit.returncode != 2:
            raise RuntimeError("Expected a pending manual review")
    print(json.dumps({"fixture": args.mode, "output": str(output)}))


if __name__ == "__main__":
    main()
