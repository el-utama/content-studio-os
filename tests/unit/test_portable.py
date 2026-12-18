"""Exercise portable exchanges without Hermes or a model connection."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from engine.portable.catalog import ROOT, discover, instructions
from engine.portable.contracts import CONTRACTS, contract_for, envelope_schema
from engine.portable.prompt import make_prompt
from engine.portable.references import read_references
from engine.portable.tools import call_tool, model_definitions, repo_path
from engine.portable.validation import parse_json, response_errors


def hook_response(hooks):
    return {"protocol": "1.0", "skill": "hook-lab", "contract": "hooks",
            "status": "draft", "payload": {"hooks": hooks}, "blockers": []}


class PortableTests(unittest.TestCase):
    def test_catalog_and_default_contracts(self):
        skills = discover()
        self.assertGreater(len(skills), 20)
        for name in skills:
            self.assertTrue(instructions(name))
            self.assertIn(contract_for(name), CONTRACTS)
        self.assertEqual(contract_for("hook-lab"), "hooks")
        with self.assertRaises(ValueError):
            instructions("missing")

    def test_hooks_and_blocked(self):
        response = hook_response(["One", "Two"])
        self.assertEqual(response_errors(response, "hook-lab", "hooks"), [])
        response["payload"]["hooks"] = ["One", " one "]
        self.assertTrue(response_errors(response, "hook-lab", "hooks"))
        response.update(status="blocked", payload=None, blockers=["No research tool"])
        self.assertEqual(response_errors(response, "hook-lab", "hooks"), [])
        response["blockers"] = []
        self.assertTrue(response_errors(response, "hook-lab", "hooks"))

    def test_strict_envelope_and_json(self):
        for raw in ('{"a": 1, "a": 2}', '{"a": NaN}', '{"a": Infinity}', '{"a": 1e999}'):
            with self.assertRaises(ValueError):
                parse_json(raw)
        response = hook_response(["One"])
        response["skill"] = "other"
        self.assertTrue(response_errors(response, "hook-lab", "hooks"))
        response["skill"] = "hook-lab"
        response["extra"] = 1
        self.assertTrue(response_errors(response, "hook-lab", "hooks"))

    def test_artifact_semantics_and_schema_references(self):
        script = json.loads((ROOT / "tests/fixtures/script.json").read_text("utf-8"))
        response = {"protocol": "1.0", "skill": "script-studio", "contract": "script",
                    "status": "draft", "payload": script, "blockers": []}
        self.assertEqual(response_errors(response, "script-studio", "script"), [])
        script["payoff_scene"] = "missing"
        self.assertTrue(response_errors(response, "script-studio", "script"))

    def test_prompt_and_reference_boundaries(self):
        prompt = make_prompt("hook-lab", "hooks", {"topic": chr(96) * 5})
        self.assertIn(chr(96) * 6, prompt)
        self.assertIn("Response schema", prompt)
        self.assertEqual(envelope_schema("hook-lab", "hooks")["properties"]["skill"]["const"], "hook-lab")
        with self.assertRaises(ValueError):
            read_references(["../outside.md"], ROOT)
        self.assertTrue(read_references(["docs/architecture/handoffs.md"], ROOT))

    def test_cli_roundtrip(self):
        command = [sys.executable, str(ROOT / "scripts/portable.py")]
        example = ROOT / "examples/portable"
        result = subprocess.run(command + ["prepare", "--skill", "hook-lab", "--input",
                                           str(example / "hook-request.json")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Response schema", result.stdout)
        result = subprocess.run(command + ["extract", "--skill", "hook-lab", "--response",
                                           str(example / "hook-response.json")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(json.loads(result.stdout)["hooks"]), 3)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "blocked.json"
            response = hook_response([])
            response.update(status="blocked", payload=None, blockers=["No tool"])
            path.write_text(json.dumps(response), encoding="utf-8")
            result = subprocess.run(command + ["extract", "--skill", "hook-lab", "--response", str(path)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)

    def test_host_tools(self):
        names = {tool["name"] for tool in model_definitions()}
        self.assertIn("build_video", names)
        result = call_tool("route", {"mode": "quick"})
        self.assertEqual(result["exit_code"], 0, result["stderr"])
        self.assertEqual(json.loads(result["stdout"])["mode"], "quick")
        with self.assertRaises(ValueError):
            call_tool("build_video", {"script": "tests/fixtures/script.json",
                                      "destination": "projects/example"})
        with self.assertRaises(ValueError):
            call_tool("route", {"mode": "quick", "extra": True})
        with self.assertRaises(ValueError):
            repo_path("../outside.json", ROOT)
        with self.assertRaises(ValueError):
            repo_path("docs/output", ROOT, output=True)
        with patch("engine.portable.tools.subprocess.run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = "{}"
            run.return_value.stderr = ""
            result = call_tool("build_video", {"script": "tests/fixtures/script.json",
                                               "destination": "projects/example"}, allow_write=True)
            self.assertEqual(result["exit_code"], 0)
            argv = run.call_args.args[0]
            self.assertEqual(argv[1], str(ROOT / "scripts/produce.py"))
            self.assertEqual(argv[2], "video")
            self.assertNotIn("shell", run.call_args.kwargs)

    def test_portable_cannot_claim_execution(self):
        for contract in ("audit", "production"):
            payload = json.loads((ROOT / f"tests/fixtures/{contract}.json").read_text("utf-8"))
            response = {"protocol": "1.0", "skill": "render-auditor", "contract": contract,
                        "status": "draft", "payload": payload, "blockers": []}
            self.assertTrue(response_errors(response, "render-auditor", contract))
