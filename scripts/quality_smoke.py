"""Exercise real repair, audio inspection, and review invalidation on synthetic media."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.quality.probe import run_tool


def invoke(script, arguments, expected):
    result = subprocess.run([sys.executable, str(ROOT / "scripts" / script), *map(str, arguments)],
                            capture_output=True, text=True, check=False)
    if result.returncode != expected:
        raise RuntimeError(f"{script}: {result.returncode}\n{result.stdout}\n{result.stderr}")


def main():
    require_python()
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary)
        script = json.loads((ROOT / "tests/fixtures/m3/video.json").read_text("utf-8"))
        script["scenes"] = script["scenes"][:1]
        script["scenes"][0]["end"] = 2
        script["duration_seconds"] = 2
        script["payoff_scene"] = script["scenes"][0]["id"]
        script_path, video = folder / "script.json", folder / "input.mp4"
        script_path.write_text(json.dumps(script), encoding="utf-8")
        run_tool("ffmpeg", ["-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                            "testsrc2=size=360x640:rate=24", "-f", "lavfi", "-i",
                            "sine=frequency=440:duration=2", "-t", "2", "-c:v", "libx264",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", str(video)])
        run = folder / "repair"
        invoke("revise_video.py", [script_path, video, run], 2)
        attempts = json.loads((run / "attempts.json").read_text("utf-8"))["attempts"]
        if len(attempts) != 1 or attempts[0]["result"] != "DRAFT":
            raise RuntimeError("Unexpected repair result")
        candidate = run / "candidate-1"
        template = json.loads((run / "audit-1/review-template.json").read_text("utf-8"))
        # Simulated sign-off for testing only.
        template["global"] = dict.fromkeys(template["global"], "pass")
        for scene in template["scenes"].values():
            for key in scene:
                scene[key] = "pass"
        review = folder / "review.json"
        review.write_text(json.dumps(template), encoding="utf-8")
        invoke("audit_video.py", [candidate / "script.json", candidate / "video.mp4",
                                   folder / "approved", "--review", review], 0)
        template["video_sha256"] = "stale"
        review.write_text(json.dumps(template), encoding="utf-8")
        invoke("audit_video.py", [candidate / "script.json", candidate / "video.mp4",
                                   folder / "stale", "--review", review], 1)
        print("Synthetic repair, audio audit and stale-review checks passed.")


if __name__ == "__main__":
    main()
