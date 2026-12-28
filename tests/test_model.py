import unittest
import sqlite3
from pathlib import Path
import pandas as pd

class Model(unittest.TestCase):
    def test_sql(self):
        with sqlite3.connect('data/processed/games.db') as db:
            for path in sorted(Path('sql').glob('*.sql')):
                d=pd.read_sql_query(path.read_text(),db)
                self.assertFalse(d.empty)
                if 'region' in d:
                    self.assertEqual(set(d.region),{'NA','EU','JP','Other'})
                    self.assertTrue((d.groupby('region').share.sum()-1).abs().lt(1e-8).all())
                if 'genre_hhi' in d:
                    self.assertTrue(d.genre_hhi.between(0,1.00000001).all())
                if 'relative' in d:
                    self.assertEqual(len(d),129)
    def test_correlations(self):
        a=pd.read_csv('reports/associations.csv')
        self.assertTrue(a.pearson.dropna().abs().le(1).all())
        self.assertEqual(a.query("group=='paired'").n.tolist(),[7015,7015])
        self.assertEqual(len(pd.read_csv('reports/sensitivity.csv')),30)
