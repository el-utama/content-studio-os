import unittest
from engine.validation.references import evidence_reference_errors


class ReferenceTests(unittest.TestCase):
    def test_known_and_unknown_references(self):
        script = {"project_id":"p", "claim_evidence_map":[{"evidence_ids":["e1","e2"]}]}
        evidence = [{"project_id":"p", "id":"e1"}]
        self.assertEqual(evidence_reference_errors(script, evidence), ["Unknown evidence ID: e2"])

    def test_duplicate_and_wrong_project(self):
        script = {"project_id":"p", "claim_evidence_map":[]}
        evidence = [{"project_id":"p","id":"e1"}, {"project_id":"q","id":"e1"}]
        self.assertEqual(len(evidence_reference_errors(script, evidence)), 2)
