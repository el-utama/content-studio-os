import unittest
from datetime import date

from engine.research.signals import assess_signals, canonical_url


def record(id="e1", url="https://example.org/post", family="creator1", **kwargs):
    return {"id": id, "url": url, "source_family": family, "platform": "instagram",
            "source_type": "organic", "signal_key": "label-demo",
            "published_at": "2026-12-15", "checked_at": "2026-12-17T12:00:00+07:00", "region": "ID",
            "observation": "Illustrative test observation", **kwargs}


class SignalTests(unittest.TestCase):
    def test_canonical_url(self):
        self.assertEqual(canonical_url("https://EXAMPLE.org/post/?utm_source=x&a=1#x"),
                         "https://example.org/post?a=1")
        with self.assertRaises(ValueError):
            canonical_url("file:///private")

    def test_scope_duplicates_and_families(self):
        records = [record(), record("dup", "https://example.org/post?utm_source=x"),
                   record("e2", "https://example.org/2", "creator2"),
                   record("paid", "https://example.org/3", "creator3", source_type="paid"),
                   record("old", "https://example.org/4", published_at="2025-01-01"),
                   record("region", "https://example.org/5", region="US")]
        result = assess_signals(records, date(2026, 12, 10), date(2026, 12, 17), "ID")
        self.assertEqual(len(result["accepted"]), 3)
        self.assertEqual(len(result["excluded"]), 3)
        self.assertEqual(result["groups"][0]["strength"], "corroborated")
        self.assertEqual(result["groups"][1]["strength"], "limited")

    def test_unrelated_signals_do_not_corroborate(self):
        result = assess_signals([record(), record("e2", "https://example.org/2", "creator2",
                                                  signal_key="other")],
                                date(2026, 12, 10), date(2026, 12, 17), "ID")
        self.assertTrue(all(g["strength"] == "limited" for g in result["groups"]))

    def test_reversed_window(self):
        with self.assertRaises(ValueError):
            assess_signals([], date(2026, 12, 17), date(2026, 12, 10), "ID")
