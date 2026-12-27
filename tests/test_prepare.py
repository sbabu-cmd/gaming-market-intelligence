import unittest
import pandas as pd
from src.prepare import clean,REG

class Snapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=pd.read_csv('data/raw/games.csv',dtype=str,keep_default_na=False)
        cls.x,cls.r,cls.a=clean(cls.raw)

    def test_schema(self):
        with self.assertRaises(ValueError):
            clean(self.raw.drop(columns='Genre'))

    def test_invalid_score(self):
        with self.assertRaises(ValueError):
            clean(self.raw.head().assign(User_Score='11'))

    def test_keys(self):
        self.assertTrue(self.x.release_id.is_unique)
        self.assertEqual(len(self.x),16715)
        self.assertEqual(self.a['repeat_keys'],1)
        self.assertEqual(self.x.Year_of_Release.isna().sum(),272)

    def test_regions(self):
        self.assertFalse(self.r.duplicated(['region','release_id']).any())
        self.assertTrue(self.r.groupby('release_id').size().eq(4).all())
        self.assertAlmostEqual(self.r.units_m.sum(),8913.15)
        self.assertAlmostEqual(self.x.Global_Sales.sum(),8917.39)

    def test_nulls(self):
        self.assertEqual(self.x.user100.isna().sum(),9127)
        self.assertTrue(self.x.user100.dropna().between(0,100).all())

    def test_screen(self):
        z=self.x.query('eligible==1 and user100>=80 and relative<1')
        self.assertEqual(len(z),129)
        self.assertTrue((z.peers>=10).all() and (z.User_Count>=30).all())
