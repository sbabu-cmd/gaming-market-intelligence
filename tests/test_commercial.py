import unittest
import pandas as pd
from gamescope.commercial import cohorts


class Sales(unittest.TestCase):
    def test_repeat(self):
        parts = cohorts(
            pd.DataFrame(
                dict(
                    Name=list("abaca"),
                    Year_of_Release=[2008, 2009, 2010, 2012, 2013],
                    Global_Sales=[1] * 5,
                )
            )
        )
        self.assertEqual([list(p.Name) for p in parts], [["b"], ["c"], ["a"]])
