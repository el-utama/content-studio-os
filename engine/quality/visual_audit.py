"""Measure representative frames for every scene of a rendered video."""
from .audio import inspect_audio
from .frames import frame_signal, save_frame
from .probe import inspect_video


def measure(script, video, directory) -> dict:
    metadata = inspect_video(video)
    issues = []

    def issue(scene, fix, severity="blocker"):
        issues.append({"scene_id": scene, "owner": "hyperframes-production",
                       "severity": severity, "fix": fix})

    if (metadata["width"], metadata["height"]) != (1080, 1920):
        issue(None, "Render at 1080 × 1920.")
    if metadata["fps"] <= 0:
        issue(None, "Provide a video with a valid frame rate.")
    if metadata["codec"] != "h264" or "mp4" not in metadata["container"]:
        issue(None, "Export an H.264 MP4 for this delivery profile.")
    tolerance = max(0.1, 2 / metadata["fps"]) if metadata["fps"] > 0 else 0.1
    if abs(metadata["duration"] - script["duration_seconds"]) > tolerance:
        issue(None, "Match the rendered duration to the script timeline.")
    if any(s["narration"] for s in script["scenes"]) and not metadata["audio_streams"]:
        issue(None, "Narration is specified but the render has no audio stream.")
    audio = inspect_audio(video) if metadata["audio_streams"] else None
    if audio and audio["mean_db"] <= -60:
        issue(None, "Inspect the silent or very quiet audio track.",
              "blocker" if any(s["narration"] for s in script["scenes"]) else "warning")
    if audio and audio["peak_db"] >= -0.1:
        issue(None, "Check audio for clipping near full scale.", "warning")
    frames = []
    for index, scene in enumerate(script["scenes"]):
        start, end = scene["start"], scene["end"]
        samples = [start + (end - start) * fraction for fraction in (0.5, 0.8)]
        if samples[-1] >= metadata["duration"]:
            issue(scene["id"], "Scene extends beyond the rendered video.")
            continue
        signals = [frame_signal(video, t) for t in samples]
        if any(s["near_black"] or s["near_uniform"] for s in signals):
            issue(scene["id"], "Inspect and replace a dark or uniform sampled frame.")
        name = f"scene-{index + 1:02}.png"
        save_frame(video, samples[0], directory / name)
        frames.append({"scene_id": scene["id"], "image": name,
                       "sample_seconds": samples, "signals": signals})
    return {"metadata": metadata, "audio": audio, "frames": frames, "issues": issues}
