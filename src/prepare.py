"""Run from repository root. Units throughout are millions of copies."""
import json
import sqlite3
from pathlib import Path
import pandas as pd
import numpy as np

OUT = Path('data/processed')
FIELDS = 'Name Platform Year_of_Release Genre Publisher NA_Sales EU_Sales JP_Sales Other_Sales Global_Sales Critic_Score Critic_Count User_Score User_Count Developer Rating'.split()
REG = FIELDS[5:9]
KEY = FIELDS[:3]


def clean(raw):
    if list(raw) != FIELDS:
        raise ValueError('Schema changed')
    x = raw.apply(lambda s: s.str.strip().replace({'':None,'N/A':None,'tbd':None,'Unknown':None}))
    audit = dict(rows=len(x), exact_duplicates=int(x.duplicated().sum()),
                 missing=x.isna().sum().to_dict())
    x = x.dropna(subset=['Name']).copy()
    for c in FIELDS[5:14]:
        x[c] = pd.to_numeric(x[c],errors='raise')
        if (x[c]<0).any() or np.isinf(x[c]).any():
            raise ValueError(c)
    if x[FIELDS[5:10]].isna().any().any() or x.Critic_Score.max()>100 or x.User_Score.max()>10:
        raise ValueError('Invalid volume or score')
    y = pd.to_numeric(x.Year_of_Release,errors='coerce')
    audit['outside_window'] = int((y.notna() & ~y.between(1970,2016)).sum())
    x['Year_of_Release'] = y.where(y.between(1970,2016)).astype('Int64')
    x.Platform = x.Platform.str.upper().replace({'X360':'XBOX 360','XONE':'XBOX ONE','XB':'XBOX'})
    x.Genre = x.Genre.str.title().replace({'Role-Playing':'RPG'})
    x = x.sort_values('Global_Sales',ascending=False,kind='stable')
    # Suppress undated collisions with dated records.
    conflict = x.duplicated(KEY[:2],keep=False) & x.Year_of_Release.isna()
    audit['ambiguous_undated'] = int(conflict.sum())
    audit['repeat_keys'] = int(x.duplicated(KEY).sum())
    x = x[~conflict].drop_duplicates(KEY).copy()
    x['release_id'] = x.index+1
    x['user100'] = x.User_Score*10
    x['gap'] = x.user100-x.Critic_Score
    x['log_sales'] = np.log10(x.Global_Sales)
    g = x.groupby(['Genre','Platform','Year_of_Release']).Global_Sales
    x['peers'] = g.transform('size')
    x['median_m'] = g.transform('median')
    x['relative'] = (x.Global_Sales/x.median_m).where(x.peers>=10)
    x['eligible'] = (x.relative.notna() & x.user100.notna() & (x.User_Count>=30)).astype(int)
    x['quadrant'] = np.where(x.eligible==0,'Insufficient evidence',
        pd.Series(np.where(x.user100>=80,'High','Below 80'),index=x.index)
        + np.where(x.relative<1,' / below median',' / at or above median'))
    delta = (x[REG].sum(axis=1)-x.Global_Sales).round(4)
    audit.update(releases=len(x), titles=x.Name.nunique(), publishers=x.Publisher.nunique(),
                 global_m=round(x.Global_Sales.sum(),3), regional_minus_global_m=round(delta.sum(),3),
                 rounding_differences=int(delta.ne(0).sum()),max_abs_m=float(delta.abs().max()),
                 final_missing=x.isna().sum().to_dict(),quadrants=x.quadrant.value_counts().to_dict())
    regions = x.melt(id_vars='release_id',value_vars=REG,var_name='region',value_name='units_m')
    regions.region = regions.region.str.replace('_Sales','',regex=False)
    return x.drop(columns=REG),regions,audit


def build():
    x,r,a = clean(pd.read_csv('data/raw/games.csv',dtype=str,keep_default_na=False))
    Path('reports/quality.json').write_text(json.dumps(a,indent=2,default=float)+'\n')
    with sqlite3.connect(OUT/'games.db') as db:
        for name,frame in [('releases',x),('regional',r)]:
            frame.to_sql(name,db,index=False,if_exists='replace')
            frame.to_csv(OUT/(name+'.csv'),index=False,float_format='%.10g')
        db.execute('CREATE UNIQUE INDEX release_key ON releases(release_id)')
        db.execute('CREATE UNIQUE INDEX market_key ON regional(release_id, region)')


if __name__=='__main__':
    build()
