"""Verify Hermes skill loading and deterministic local workflows without inference."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.workflows.router import RouteRequest, route


def deny_network(event, args):
    if event in ("socket.connect", "socket.getaddrinfo"):
        raise RuntimeError("Network access is disabled in the Hermes skill check")


def verify_skills(home):
    os.environ["HERMES_HOME"] = str(home)
    (home / "config.yaml").write_text(json.dumps(
        {"skills": {"external_dirs": [str(ROOT / "skills")]}}), encoding="utf-8")
    sys.addaudithook(deny_network)
    import yaml
    from hermes_cli.fallback_config import get_fallback_chain
    provider_example = yaml.safe_load((ROOT / "config/hermes-providers.example.yaml").read_text("utf-8"))
    chain = get_fallback_chain(provider_example)
    if (provider_example["model"] != {"provider": "nous", "default": "openai/gpt-5.6-luna"}
            or chain != [{"provider": "nvidia", "model": "nvidia/nemotron-3-super-120b-a12b"}]):
        raise RuntimeError("Unexpected provider example")
    from tools.skills_tool import skill_view
    from agent.prompt_builder import build_context_files_prompt
    context = build_context_files_prompt(cwd=str(ROOT), skip_soul=True)
    if "HyperFrames" not in context or "Canva" not in context:
        raise RuntimeError("Hermes project context was not loaded")
    names = ("content-director", "workflow-router", "hook-lab", "hyperframes-production",
             "render-auditor", "revision-coordinator")
    paths = {p.parent.name: p for p in (ROOT / "skills").rglob("SKILL.md")}
    for name in names:
        result = json.loads(skill_view(name, preprocess=False))
        if not result.get("success") or paths[name].read_text("utf-8").strip() not in result.get("content", ""):
            raise RuntimeError(f"Hermes loaded an unexpected skill: {name}")
    from hermes_cli import projects_db
    with projects_db.connect_closing(home / "projects.db") as connection:
        project_id = projects_db.create_project(connection, name="Content Studio OS",
                                                primary_path=str(ROOT))
        projects_db.set_active(connection, project_id)
        project = projects_db.get_project(connection, project_id)
        if not project or Path(project.primary_path).resolve() != ROOT:
            raise RuntimeError("Hermes project registration failed")
    return names


def run_fixture(mode, output, python):
    # Fixed local commands only. No Hermes chat session or inference endpoint.
    result = subprocess.run([python, str(ROOT / "scripts/fixture_workflows.py"),
                             mode, str(output)], cwd=ROOT, capture_output=True, text=True,
                            timeout=300, check=False)
    if result.returncode:
        raise RuntimeError(f"Fixture {mode} failed: {result.stderr[-2000:]}")


def main():
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", action="store_true", help="Retain local outputs under projects/")
    parser.add_argument("--project-python", default=sys.executable,
                        help="Python 3.14 with requirements.lock installed")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="studio-hermes-") as home:
        skills = verify_skills(Path(home))
        directory = Path(tempfile.mkdtemp(prefix="offline-smoke-", dir=ROOT / "projects"))
        try:
            quick = route(RouteRequest("quick", intent="hook"))
            video = route(RouteRequest("full", deliverable="video"))
            if "hook-lab" not in quick["stages"] or video["backend"] != "hyperframes":
                raise RuntimeError("Unexpected workflow route")
            run_fixture("hook", directory / "hook", args.project_python)
            run_fixture("video", directory / "video", args.project_python)
            hooks = json.loads((directory / "hook/hooks.json").read_text("utf-8"))["hooks"]
            audit = json.loads((directory / "video/audit/audit.json").read_text("utf-8"))
            if len(set(hooks)) != 5 or audit["status"] != "DRAFT":
                raise RuntimeError("Unexpected fixture results")
            if not (directory / "video/render/preview.mp4").is_file():
                raise RuntimeError("Missing rendered video")
            print(json.dumps({"status": "pass", "scope": "offline skill and fixture integration",
                              "skills": skills, "hermes_project": "verified in temporary profile",
                              "video_review": audit["status"],
                              "provider_example": "parsed offline", "live_model": "not tested",
                              "output": str(directory) if args.keep else "temporary"}, indent=2))
        finally:
            if not args.keep:
                shutil.rmtree(directory)


if __name__ == "__main__":
    main()
