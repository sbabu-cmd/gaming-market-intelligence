import unittest
import pandas as pd
from gamescope.sentiment import split, metrics


class Claims(unittest.TestCase):
    def test_isolation(self):
        d = pd.DataFrame(
            [
                dict(
                    language="english",
                    app_id=1,
                    review_id=i,
                    human=h,
                    claim=text,
                    start=0,
                    end=len(text),
                    subject="bugs",
                    polarity=p,
                )
                for i, h, text, p in [
                    ("a", True, "stutter", "complaint"),
                    ("a", False, "other sentence", "praise"),
                    ("b", False, "stutter", "complaint"),
                    ("c", False, "unique", "neutral"),
                    ("d", True, "freeze", "neutral"),
                    ("d", True, "freeze", "complaint"),
                ]
            ]
        )
        train, test = split(d)
        self.assertEqual(train.review_id.tolist(), ["c"])
        self.assertEqual(test.review_id.tolist(), ["a"])

    def test_missed_class(self):
        self.assertAlmostEqual(metrics(["x", "y"], ["x", "x"])["macro_f1"], 1 / 3)
