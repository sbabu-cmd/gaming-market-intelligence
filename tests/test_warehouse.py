import sqlite3, unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import pandas as pd
from gamescope import acquire
from gamescope.warehouse import update, catalog


class Warehouse(unittest.TestCase):
    def test_replay_and_changes(self):
        with sqlite3.connect(":memory:") as db:
            d = pd.DataFrame(
                dict(app_id=[1, 2], name=["game", "port"], reviews=[12, 30])
            )
            update(db, d, "one")
            update(db, d, "one")
            update(db, d.head(1).assign(reviews=14), "two")
            self.assertEqual(
                db.execute("select kind from history order by rowid").fetchall(),
                [("added",), ("added",), ("changed",), ("removed",)],
            )
            self.assertEqual(
                db.execute("select reviews from catalog").fetchone()[0], 14
            )

    def test_bad_download_preserves_previous(self):
        with (
            TemporaryDirectory() as tmp,
            patch.object(acquire, "RAW", Path(tmp)),
            patch.object(acquire.subprocess, "run"),
        ):
            old = Path(tmp) / "sample"
            old.write_text("original")
            with self.assertRaises(ValueError):
                acquire.ensure(
                    "sample", dict(sha256="wrong", url="https://example.org")
                )
            self.assertEqual(old.read_text(), "original")

    def test_missing_schema(self):
        from io import StringIO

        with self.assertRaises(ValueError):
            catalog(StringIO("AppID,Name\n1,example"))
