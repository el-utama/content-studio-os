"""Allowlisted host adapter for portable tool definitions."""
import json
import os
from pathlib import Path
import subprocess
import sys
from jsonschema import Draft202012Validator
from .catalog import ROOT


def definitions(root: Path = ROOT) -> list[dict]:
    return json.loads((root / "config/portable-tools.json").read_text("utf-8"))["tools"]


def model_definitions(root: Path = ROOT) -> list[dict]:
    return [{key: tool[key] for key in ("name", "description", "parameters")}
            for tool in definitions(root)]


def repo_path(value: str, root: Path, output: bool = False) -> str:
    path = (root / value).resolve()
    base = (root / "projects").resolve() if output else root.resolve()
    if (Path(value).is_absolute() or not base.is_relative_to(root.resolve())
            or not path.is_relative_to(base)):
        raise ValueError("Output must be under projects/" if output else "Input must be inside the repository")
    if not output and (path.suffix.lower() != ".json" or not path.is_file()):
        raise ValueError("Input must be an existing JSON file")
    return str(path)


def call_tool(name: str, arguments: object, allow_write: bool = False,
              root: Path = ROOT) -> dict:
    tools = {tool["name"]: tool for tool in definitions(root)}
    if name not in tools:
        raise ValueError("Unknown tool")
    tool = tools[name]
    errors = list(Draft202012Validator(tool["parameters"]).iter_errors(arguments))
    if errors:
        raise ValueError(errors[0].message)
    if tool["effects"] == "write" and not allow_write:
        raise ValueError("Write access requires --allow-write from the host")
    argv = [sys.executable, str(root / tool["script"]), *tool.get("prefix", [])]
    for key in tool["arguments"]:
        value = arguments[key]
        if key in ("file", "script", "destination"):
            value = repo_path(value, root, output=key == "destination")
        argv.append(value)
    env = {**os.environ, "PYTHONUTF8": "1"}
    result = subprocess.run(argv, cwd=root, capture_output=True, text=True,
                            encoding="utf-8", env=env, timeout=120, check=False)
    return {"exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
