"""Synthetic handoff fixtures, with no external search or model calls."""
import json
import unittest
from datetime import date
from pathlib import Path

from engine.research.signals import assess_signals
from engine.validation.references import evidence_reference_errors
from engine.validation.validate import validate
from engine.workflows.router import RouteRequest, route
from engine.workflows.strategy import idea_errors

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


class HandoffTests(unittest.TestCase):
    def test_research_to_script(self):
        records = json.loads((FIXTURES / "m2/signals.json").read_text())
        ideas = json.loads((FIXTURES / "m2/ideas.json").read_text())
        signals = assess_signals(records, date(2026, 12, 10), date(2026, 12, 17), "ID")
        ids = {r["id"] for r in signals["accepted"]}
        self.assertEqual(signals["groups"][0]["strength"], "corroborated")
        self.assertEqual(idea_errors(ideas, ids), [])
        plan = route(RouteRequest("full", research=True))
        self.assertLess(plan["stages"].index("evidence-review"),
                        plan["stages"].index("script-studio"))
        script = json.loads((FIXTURES / "script.json").read_text())
        script["claim_evidence_map"] = [{"claim":"Read the label", "evidence_ids":["e1"],
                                         "unverified":False}]
        evidence = json.loads((FIXTURES / "evidence.json").read_text())
        self.assertEqual(validate("script", script, FIXTURES), [])
        self.assertEqual(evidence_reference_errors(script, [evidence]), [])
        script["claim_evidence_map"][0]["evidence_ids"] = ["missing"]
        self.assertTrue(evidence_reference_errors(script, [evidence]))

    def test_invalid_idea(self):
        idea = {"content_id":"x", "audience":"A", "angle":"B", "core_message":"C",
                "payoff":"D", "objective":"E", "evidence_ids":["missing"]}
        self.assertTrue(idea_errors([idea, idea], set()))
