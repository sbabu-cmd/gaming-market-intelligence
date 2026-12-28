import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import pandas as pd

class Public(unittest.TestCase):
    def test_totals(self):
        d=pd.read_csv('tableau/public/Genres.csv').set_index('Genre')
        self.assertEqual(len(d),12)
        self.assertEqual(d.Releases.sum(),16715)
        self.assertAlmostEqual(d.Millions.sum(),8917.39)
        self.assertEqual(d.Paired.sum(),7015)
        self.assertEqual(d.Eligible.sum(),2392)
        self.assertEqual(d.Flagged.sum(),129)
        self.assertEqual(d.loc['RPG','JPIndex'],2.613)
        for col in ['Share','JPPercent','EUPercent','NAPercent','OtherPercent']:
            self.assertAlmostEqual(d[col].sum(),100,delta=.006)
        p=pd.read_csv('tableau/public/Publishers.csv')
        self.assertEqual(len(p),10)
        self.assertEqual(p.iloc[0].Publisher,'Nintendo')
        self.assertAlmostEqual(p.iloc[0].Percent,20.06)

    def test_package(self):
        path=Path('tableau/Gaming Intelligence.twbx')
        with ZipFile(path) as z:
            self.assertEqual(sorted(z.namelist()),['Data/Genres.hyper','Data/Publishers.hyper','Gaming Intelligence.twb'])
            xml=z.read('Gaming Intelligence.twb')
            root=ET.fromstring(xml)
            for token in [b'/Users/',b'catalog.csv',b'release_id',b'User_Score',b'markets.csv']:
                self.assertNotIn(token,xml)
            for c in root.findall('.//connection'):
                self.assertEqual(c.get('class'),'hyper')
                self.assertIn(c.get('dbname'),z.namelist())
            self.assertEqual(len(root.findall('./dashboards/dashboard')),4)
            self.assertEqual(len(root.findall('./actions/action')),8)

    def test_server_sheet_references(self):
        with ZipFile('tableau/Gaming Intelligence.twbx') as z:
            root=ET.fromstring(z.read('Gaming Intelligence.twb'))
        sheets={s.get('name') for s in root.findall('./worksheets/worksheet')}
        dashboards={s.get('name') for s in root.findall('./dashboards/dashboard')}
        self.assertEqual(len(sheets),16)
        for dashboard in root.findall('./dashboards/dashboard'):
            layout=dashboard.find("./zones/zone[@type-v2='layout-basic']")
            self.assertIsNotNone(layout)
            charts=layout.findall("./zone[@name]")
            self.assertEqual(len(charts),4)
            self.assertTrue(all('param' not in chart.attrib for chart in charts))
        for name in sheets | dashboards:
            self.assertRegex(name,r'^[A-Za-z0-9]+$')
        self.assertEqual(sheets,{z.get('name') for z in root.findall('.//zone[@name]')})
        self.assertEqual(sheets,{v.get('name') for v in root.findall('.//viewpoint')})
        for action in root.findall('./actions/action'):
            source=action.find('source')
            self.assertIn(source.get('dashboard'),dashboards)
            if source.get('worksheet'):
                self.assertIn(source.get('worksheet'),sheets)
                self.assertEqual(action.find(".//param[@name='exclude']").get('value'),source.get('worksheet'))
                self.assertTrue(action.find('link').get('expression').startswith('tsl:'+source.get('dashboard')+'?'))
