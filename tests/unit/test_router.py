import unittest

from engine.workflows.router import RouteRequest, route


class RouterTests(unittest.TestCase):
    def test_quick_intents(self):
        for intent, skill in (("hook", "hook-lab"), ("script", "script-studio"),
                              ("cta", "cta-lab"), ("edit", "script-polisher")):
            with self.subTest(intent=intent):
                plan = route(RouteRequest("quick", intent=intent))
                self.assertIn(skill, plan["stages"])
                self.assertNotIn("trend-research", plan["stages"])
                self.assertEqual(plan["execution"], "planned")

    def test_radar_and_full(self):
        radar = route(RouteRequest("radar"))
        self.assertIn("evidence-review", radar["stages"])
        full = route(RouteRequest("full", research=True, deliverable="video"))
        self.assertEqual(full["backend"], "hyperframes")
        self.assertLess(full["stages"].index("evidence-review"),
                        full["stages"].index("content-strategy"))
        self.assertIn("hyperframes-production", full["stages"])

    def test_canva_requires_explicit_request(self):
        with self.assertRaises(ValueError):
            route(RouteRequest("full", deliverable="canva"))
        self.assertEqual(route(RouteRequest("full", deliverable="canva",
                                            explicit_canva=True))["backend"], "canva")

    def test_other_modes_and_invalid_requests(self):
        for mode, stage in (("plan", "content-calendar"), ("audit", "performance-audit"),
                            ("remix", "platform-adapter")):
            self.assertIn(stage, route(RouteRequest(mode))["stages"])
        with self.assertRaises(ValueError):
            route(RouteRequest("missing"))
        with self.assertRaises(ValueError):
            route(RouteRequest("quick", deliverable="video"))
