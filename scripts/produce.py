"""Build editable media source or render a HyperFrames project."""
import argparse
import json
from pathlib import Path
import sys
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.environment.runtime import require_python
from engine.design.carousel import export_carousel
from engine.production.canva import prepare_canva
from engine.production.hyperframes import build_source, run_cli
from engine.validation.validate import validate


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("carousel", "video", "canva"):
        cmd = sub.add_parser(name)
        cmd.add_argument("script", type=Path)
        cmd.add_argument("destination", type=Path)
        if name == "video":
            cmd.add_argument("--cues", type=Path)
            cmd.add_argument("--audio", type=Path)
        if name == "canva":
            cmd.add_argument("--explicit-request", action="store_true")
    render = sub.add_parser("render")
    render.add_argument("source", type=Path)
    render.add_argument("output", type=Path)
    render.add_argument("--fps", type=int, choices=(24, 25, 30, 50, 60), default=30)
    render.add_argument("--workers", type=int, choices=range(1, 9), default=1)
    render.add_argument("--quality", choices=("draft", "looks", "delivery"), default="looks")
    args = parser.parse_args()
    try:
        if args.command == "render":
            if not (args.source / "index.html").is_file():
                raise ValueError("Source must contain index.html")
            if args.output.exists():
                raise FileExistsError("Output already exists")
            return run_cli(["render", str(args.source.resolve()), "--output",
                            str(args.output.resolve()), "--fps", str(args.fps),
                            "--workers", str(args.workers), "--quality", args.quality])
        data = json.loads(args.script.read_text("utf-8"))
        errors = validate("script", data, Path.cwd())
        if errors:
            raise ValueError("; ".join(errors))
        if args.destination.exists() and any(args.destination.iterdir()):
            raise FileExistsError("Destination must be empty")
        if args.command == "video":
            cues = json.loads(args.cues.read_text("utf-8")) if args.cues else None
            result = str(build_source(data, args.destination, cues, args.audio))
        elif args.command == "carousel":
            if data["format"] != "carousel":
                raise ValueError("Expected carousel script")
            result = export_carousel(data["scenes"], args.destination)
        else:
            if data["format"] != "carousel":
                raise ValueError("Expected carousel script")
            result = prepare_canva(data["scenes"], args.destination,
                                   explicit_request=args.explicit_request)
        print(json.dumps({"result": result}, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
