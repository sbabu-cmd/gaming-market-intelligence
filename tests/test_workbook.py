import unittest
from xml.etree import ElementTree as ET
import pandas as pd
from pathlib import Path

class Workbook(unittest.TestCase):
    def test_references(self):
        w=ET.parse('tableau/Intelligence.twb')
        sheets={s.get('name') for s in w.findall('./worksheets/worksheet')}
        self.assertEqual(len(sheets),16)
        self.assertEqual(len(w.findall('./dashboards/dashboard')),4)
        self.assertEqual(sheets,{s.get('name') for s in w.findall('.//zone')})
        for c in w.findall('.//connection'):
            p=Path('tableau')/c.get('directory')/c.get('filename')
            self.assertEqual(list(pd.read_csv(p,nrows=0)),[a.get('name') for a in c.findall('.//column')])

    def test_markets(self):
        r=pd.read_csv('data/processed/markets.csv',keep_default_na=False)
        self.assertNotIn('Global_Sales',r)
        self.assertEqual(r.release_id.nunique(),16715)
        self.assertEqual(len(r),66860)
        m=r.drop_duplicates(['region','Genre'])
        self.assertTrue((m.groupby('region').local_share.sum()-1).abs().lt(1e-8).all())
