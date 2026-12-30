import unittest
from gamescope.recommend import neighbors, score
import numpy as np
from scipy.sparse import csr_matrix


class Rec(unittest.TestCase):
    def test_support(self):
        m = neighbors(csr_matrix([[1.0, 1.0, 0.0]] * 10 + [[1.0, 0.0, 1.0]]))
        self.assertEqual(m[0, 2], 0)
        self.assertGreater(m[0, 1], 0.9)
        self.assertFalse(m.diagonal().any())

    def test_hit(self):
        self.assertEqual(score(np.arange(10)[None, :], np.eye(10)[:1])["ndcg10"], 1)
