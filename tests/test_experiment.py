import unittest
from gamescope.experiment import required, analyze


class Study(unittest.TestCase):
    def test_plan(self):
        self.assertEqual(required(), 1774)
        r = analyze(
            [dict(arm="control", events=[]), dict(arm="reason", events=[["save"]] * 2)]
        )
        self.assertEqual(r["lift"], 1)
        self.assertIsNone(r["p"])
