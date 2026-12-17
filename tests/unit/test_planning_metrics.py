import unittest
from datetime import date

from engine.analytics.metrics import ratio, summarize, experiment
from engine.planning.calendar import allocate
from engine.workflows.pacing import narration_pace


class PlanningMetricsTests(unittest.TestCase):
    def test_missing_and_comparable_metrics(self):
        self.assertIsNone(ratio(5, 0))
        self.assertIsNone(ratio(None, 10))
        posts = [{"platform":"ig", "format":"reel", "distribution":"organic",
                  "interactions":i, "reach":100} for i in (10, 20, None)]
        self.assertAlmostEqual(summarize(posts)["median_engagement_by_reach"], .15)
        with self.assertRaises(ValueError):
            summarize(posts + [{"platform":"fb"}])

    def test_experiment(self):
        self.assertEqual(experiment("opening", "current", "completion", "7 days")["status"],
                         "hypothesis")
        with self.assertRaises(ValueError):
            experiment("", "current", "completion", "7 days")

    def test_capacity_and_unscheduled(self):
        ideas = [{"content_id": str(i)} for i in range(3)]
        result = allocate(ideas, date(2026, 12, 17), days=2, capacity=1)
        self.assertEqual(result["calendar"][1]["date"], "2026-12-18")
        self.assertEqual(result["unscheduled"], [ideas[2]])
        with self.assertRaises(ValueError):
            allocate([ideas[0], ideas[0]], date.today(), 1, 1)

    def test_pacing(self):
        self.assertTrue(narration_pace("one two three four five six", 2)["needs_review"])
        with self.assertRaises(ValueError):
            narration_pace("text", 0)
