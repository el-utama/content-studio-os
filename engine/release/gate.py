"""Fail closed on missing live runs, artifacts, reviews and task evidence."""
from pathlib import Path
import subprocess
from .artifacts import verified_file
from .reviews import check_hooks, check_video, timestamp

# Update through a reviewed configuration change when the approved models change.
MODELS = {"primary": ("nous", "openai/gpt-5.6-luna"),
          "fallback": ("nvidia", "nvidia/nemotron-3-super-120b-a12b")}


def live_evidence_errors(data, root: Path) -> list[str]:
    if not isinstance(data, dict) or data.get("schema_version") != "2.0":
        return ["Live evidence v2 is missing or invalid"]
    runs = data.get("runs")
    if not isinstance(runs, dict) or set(runs) != set(MODELS):
        return ["Both primary and fallback live runs are required"]
    errors = []
    used_paths = set()
    sessions = set()
    for role, (provider, model) in MODELS.items():
        try:
            run = runs[role]
            if not isinstance(run, dict) or run.get("mode") != "live":
                raise ValueError("A live run must be declared")
            if (run.get("provider"), run.get("model")) != (provider, model):
                raise ValueError("Provider or model differs from release policy")
            for field in ("hermes_version", "session_ref"):
                if not isinstance(run.get(field), str) or not run[field].strip():
                    raise ValueError(f"Missing {field}")
            if run["session_ref"] in sessions:
                raise ValueError("Live runs must have distinct session references")
            sessions.add(run["session_ref"])
            timestamp(run.get("checked_at"))
            hook, video = run["hook"], run["video"]
            files = [verified_file(hook["artifact"], root, ".json"),
                     verified_file(hook["review"], root, ".json"),
                     verified_file(video["script"], root, ".json"),
                     verified_file(video["artifact"], root, ".mp4"),
                     verified_file(video["review"], root, ".json")]
            if len(set(files)) != len(files) or any(p in used_paths for p in files):
                raise ValueError("Evidence files must be distinct across checks and runs")
            used_paths.update(files)
            check_hooks(files[0], files[1], run["checked_at"])
            check_video(files[2], files[3], files[4], run["checked_at"], root)
        except (OSError, ValueError, TypeError, KeyError, RuntimeError, subprocess.SubprocessError) as exc:
            errors.append(f"{role}: {exc}")
    return errors


def task_gate(tasks, root: Path) -> list[str]:
    by_id = {task["id"]: task for task in tasks}
    blockers = []
    if len(by_id) != len(tasks):
        blockers.append("Duplicate task IDs")
    milestones = {task.get("milestone") for task in tasks}
    for milestone in ("M0", "M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9", "M10", "M11", "M12"):
        if milestone not in milestones:
            blockers.append(f"{milestone} is missing")
    # All milestones currently included in V1, including later isolation work.
    required = [t["id"] for t in tasks if t.get("milestone") in
                {"M0", "M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9", "M10", "M11", "M12"}]
    required = sorted(set(required) | {"M5-01", "M5-02", "M8-01", "M8-02", "M9-01", "M9-02", "M9-03", "M10-01", "M10-02", "M11-01", "M11-02", "M12-01", "M12-02"})
    root = root.resolve()
    for key in required:
        task = by_id.get(key)
        if not task or task["status"] != "done":
            blockers.append(f"{key} is not done")
        elif any(by_id.get(dep, {}).get("status") != "done" for dep in task["depends_on"]):
            blockers.append(f"{key} has incomplete dependencies")
        elif not task["evidence"] or any(
                Path(path).is_absolute() or not (root / path).resolve().is_relative_to(root)
                or not (root / path).exists() for path in task["evidence"]):
            blockers.append(f"{key} lacks evidence")
    return blockers
