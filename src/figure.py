"""Standalone report figure from the period comparisons."""
import csv
from pathlib import Path
rows=list(csv.DictReader(open('reports/periods.csv')))
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="340" viewBox="0 0 960 340">',
     '<rect width="960" height="340" fill="#0D1929" rx="15"/>']
def label(x,y,s,size=16,color='#EFF6FF'):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-family="Arial,sans-serif">{s}</text>')
label(34,42,'RPG share of regional unit sales',25)
label(34,72,'Release cohorts   /   Japan and North America   /   December 2016 snapshot',16,'#B2C9DE')
for i,d in enumerate(r for r in rows if r['region'] in ['JP','NA']):
    y=112+31*i+12*(i//2)
    v=float(d['rpg_share'])
    color='#40D6BE' if i%2==0 else '#FFBF60'
    if not i%2:
        label(34,y+16,d['period'])
    label(180,y+5,d['region'],16,color)
    svg.append(f'<rect x="226" y="{y-10}" width="{v*1760}" height="16" rx="3" fill="{color}"/>')
    label(238+v*1760,y+4,f'{v:.1%}')
label(34,319,'Source   VGChartz via Rush Kirubi   •   Known release years only   •   Units reflect cumulative sales',14,'#B2C9DE')
Path('assets/cohorts.svg').write_text('\n'.join(svg+['</svg>']))
