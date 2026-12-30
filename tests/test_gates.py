import unittest
from gamescope.gates import check, run


class Gate(unittest.TestCase):
    def test_drift(self):
        self.assertEqual(
            check(dict(apps=3, match_rate=0.8, missing={"tags": 2})),
            ["volume", "review join", "tags"],
        )

    def test_registry(self):
        run()
