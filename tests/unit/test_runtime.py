import unittest

from engine.environment.runtime import supported


class RuntimeTests(unittest.TestCase):
    def test_only_python_314_is_supported(self):
        for version in ((3, 11), (3, 12), (3, 13), (3, 15), (4, 0)):
            with self.subTest(version=version):
                self.assertFalse(supported(version))
        self.assertTrue(supported((3, 14, 11)))
