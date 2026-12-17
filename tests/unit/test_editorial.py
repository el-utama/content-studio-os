import unittest

from engine.workflows.editorial import compare_scene_ids, duplicate_headlines


class EditorialTests(unittest.TestCase):
    def test_duplicate_headlines(self):
        scenes = [{"id":"a", "headline":"Read the label!"},
                  {"id":"b", "headline":"READ THE LABEL"}]
        self.assertEqual(duplicate_headlines(scenes), ["b"])

    def test_language_alignment(self):
        self.assertFalse(compare_scene_ids({"id":[{"id":"a"},{"id":"b"}],
                                            "en":[{"id":"b"},{"id":"a"}]})["aligned"])
        self.assertTrue(compare_scene_ids({"id":[{"id":"a"}],
                                           "en":[{"id":"a"}]})["aligned"])
