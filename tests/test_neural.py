import json
from pathlib import Path
import runpy
import unittest
from unittest.mock import Mock, patch
import numpy as np


class LiveSearch(unittest.TestCase):
    def setUp(self):
        data = json.loads(Path("web/catalog.json").read_text())
        self.games = data["games"]
        self.sample = data["examples"][0]
        self.assertIsInstance(self.sample, str)
        self.encoder = Mock()
        vectors = np.zeros((len(self.games), 2))
        vectors[-1, 0] = 1
        vectors[-2, 1] = 1
        with (
            patch.dict(
                "sys.modules", {"inference.language": Mock(encode=self.encoder)}
            ),
            patch("numpy.load", return_value=vectors),
        ):
            self.rank = runpy.run_path("web/api/neural.py")["rank"]

    def test_sample_and_custom_both_encoded(self):
        self.encoder.side_effect = [np.array([[1, 0]]), np.array([[0, 1]])]
        for q, index in [(self.sample, -1), ("an unseen query", -2)]:
            result = self.rank(q, "dense")
            self.encoder.assert_called_with([q])
            self.assertEqual(result["ids"][0], self.games[index]["id"])

    def test_hybrid_and_pairs(self):
        vector = np.array([[1, 0]])
        self.encoder.side_effect = [vector, vector, np.arange(20)]
        hybrid = self.rank("portal", "hybrid")
        rerank = self.rank("portal", "rerank")
        pairs = self.encoder.call_args.args[0]
        self.assertTrue(self.encoder.call_args.kwargs["pairs"])
        self.assertEqual(len(pairs), 20)
        self.assertEqual(len(set(rerank["ids"])), 10)
        self.assertNotEqual(hybrid["ids"], rerank["ids"])
