import csv
import tempfile
import unittest
from pathlib import Path
from src.prepare import prepare

class PrepareTest(unittest.TestCase):
    def test_tidy_and_validate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.csv"
            source.write_text("Rank,Name,Platform,Year,Genre,Publisher,NA_Sales,EU_Sales,JP_Sales,Other_Sales,Global_Sales\n1,Example,PC,2012,Puzzle,N/A,1.2,0.5,0.1,0.2,2.0\n2,Invalid,PC,2013,Action,A,-1,0,0,0,1\n1,Duplicate,PC,2014,Puzzle,A,0,0,0,0,0\n3,Unknown year,DS,N/A,Action,A,0,0,0.4,0,0.4\n")
            report = prepare(source, root / "out")
            self.assertEqual(report["retained_releases"], 2)
            self.assertEqual(report["tidy_rows"], 8)
            self.assertEqual(report["invalid_sales"], 1)
            self.assertEqual(report["invalid_or_duplicate_rank"], 1)
            self.assertEqual(report["missing_or_out_of_scope_year"], 1)
            with (root / "out" / "regional_sales.csv").open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(rows[0]["publisher"], "Unknown")
            self.assertEqual(rows[-1]["release_year"], "")
            self.assertEqual(report["regional_totals_millions"]["Japan"], "0.5")

    def test_invalid_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source.csv"
            source.write_text("name,year\nTest,2000\n")
            with self.assertRaises(ValueError):
                prepare(source, Path(tmp) / "out")

if __name__ == "__main__":
    unittest.main()
