import unittest
from fastapi.testclient import TestClient
from unittest.mock import patch
import pandas as pd
import json
from pathlib import Path
from gamescope.api import app


class Api(unittest.TestCase):
    @patch("gamescope.api.engine")
    def test_fallback(self, e):
        s = e.return_value
        s.data = pd.DataFrame({"app_id": [7]})
        s.rank.side_effect = [RuntimeError(), [0]]
        c = TestClient(app)
        self.assertEqual(
            c.get("/search?q=test&mode=dense").json(), dict(method="bm25", ids=[7])
        )
        self.assertEqual(c.get("/search?q=").status_code, 422)
        self.assertFalse(c.get("/ask?q=2029").json()["source"])

    def test_public(self):
        data = json.loads(Path("web/catalog.json").read_text())
        ids = {g["id"] for g in data["games"]}
        self.assertEqual(len(ids), 3000)
        for g in data["games"]:
            self.assertEqual(
                set(g), set("id title tags reviews positive related".split())
            )
            self.assertTrue(set(g["related"]) <= ids)
