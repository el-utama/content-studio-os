"""Build and render the M3 fixture, then verify the resulting MP4 metadata."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.environment.runtime import require_python
from engine.production.hyperframes import build_source, run_cli, ROOT
from engine.validation.validate import validate


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", type=Path, help="Empty destination to retain output")
    args = parser.parse_args()
    if not shutil.which("ffprobe"):
        raise RuntimeError("ffprobe is required")
    script = json.loads((ROOT / "tests/fixtures/m3/video.json").read_text("utf-8"))
    errors = validate("script", script, ROOT)
    if errors:
        raise ValueError(errors)
    if args.keep:
        args.keep.mkdir(parents=True, exist_ok=True)
        if any(args.keep.iterdir()):
            raise FileExistsError("--keep directory must be empty")
        directory = args.keep
        return check(directory, script)
    with tempfile.TemporaryDirectory() as temporary:
        return check(Path(temporary), script)


def check(directory, script):
    source, output = directory / "source", directory / "preview.mp4"
    build_source(script, source)
    if run_cli(["lint", str(source.resolve())]):
        return 1
    if run_cli(["render", str(source.resolve()), "--output", str(output.resolve()),
                "--fps", "24", "--workers", "2", "--quality", "draft"]):
        return 1
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-show_streams",
                                   "-show_format", "-of", "json", str(output)])
    info = json.loads(raw)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    if (video["width"], video["height"], video["r_frame_rate"]) != (1080, 1920, "24/1"):
        raise ValueError("Unexpected video dimensions or frame rate")
    if abs(float(video["duration"]) - script["duration_seconds"]) > 0.1:
        raise ValueError("Unexpected video duration")
    print(json.dumps({k: video[k] for k in
                      ("codec_name", "width", "height", "r_frame_rate", "duration", "nb_frames")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
