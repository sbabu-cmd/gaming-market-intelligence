import unittest
from gamescope.evidence import cards, answer, retrieve
from unittest.mock import patch
import numpy as np


class Evidence(unittest.TestCase):
    def test_cards(self):
        for card in cards():
            self.assertEqual(answer(card["question"]), card)
        self.assertIn("0.618", cards()[1]["answer"])
        self.assertFalse(retrieve("predict 2040 sales")["source"])

    @patch("gamescope.language.encode", return_value=np.ones((6, 1)))
    def test_ambiguous(self, _):
        self.assertFalse(retrieve("what game")["source"])
