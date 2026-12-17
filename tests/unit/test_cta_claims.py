import unittest

from engine.workflows.cta import cta_errors
from engine.workflows.editorial import compare_claim_support


class CtaClaimsTests(unittest.TestCase):
    def test_cta_prerequisites(self):
        cta = {"text":"Open the guide", "action":"open", "prerequisites":["guide-link"]}
        self.assertTrue(cta_errors(cta, set()))
        self.assertFalse(cta_errors(cta, {"guide-link"}))

    def test_claim_support_changes(self):
        before = [{"id":"c1", "evidence_ids":["e1"], "unverified":False}]
        after = [{"id":"c1", "evidence_ids":[], "unverified":True}]
        self.assertEqual(compare_claim_support(before, after)["changed_support"], ["c1"])
