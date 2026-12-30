import unittest
import numpy as np
from gamescope.search import top, fuse, measure


class Ranking(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(measure([], [1]), [0, 0, 0, 0])

    def test_rank(self):
        self.assertEqual(measure([5, 2], [2])[-1], 0.5)
        self.assertAlmostEqual(measure([2, 5], [2, 5])[2], 1)

    def test_zero_sparse(self):
        self.assertEqual(
            top(fuse(np.zeros(3), np.array([0.1, 0.8, 0.5]))).tolist(), [1, 2, 0]
        )
