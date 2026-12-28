from pathlib import Path
import numpy as np
import pandas as pd

OUT=Path('reports')
DATA=Path('data/processed')
def save(rows,name):
    pd.DataFrame(rows).to_csv(OUT/(name+'.csv'),index=False,float_format='%.6f')

def associations(x):
    rng=np.random.default_rng(418)
    rows=[]
    for group,d in [('all',x),('exclude_above_p99',x[x.Global_Sales<=x.Global_Sales.quantile(.99)]),
                    ('paired',x.dropna(subset=['gap'])), *x.groupby('Genre'), *x.groupby('Platform')]:
        for score in ['user100','Critic_Score']:
            y=d.dropna(subset=[score])
            row=dict(group=group,score=score,total=len(d),n=len(y),coverage=len(y)/len(d),
                     avg=y[score].mean(),median_sales=d.Global_Sales.median(),paired=d.gap.count(),mean_gap=d.gap.mean())
            if len(y)>=30:
                a=y[[score,'Global_Sales']]
                row.update(pearson=a.corr().iloc[0,1],spearman=a.rank().corr().iloc[0,1])
                if group=='all':
                    # Resample title clusters to keep ports together.
                    ids=pd.factorize(y.Name)[0]
                    z=a.to_numpy()
                    size=ids.max()+1
                    boot=[]
                    for _ in range(1000):
                        weights=np.bincount(rng.integers(size,size=size),minlength=size)[ids]
                        boot.append(np.corrcoef(np.repeat(z,weights,axis=0).T)[0,1])
                    row['lo'],row['hi']=np.quantile(boot,[.025,.975])
            rows.append(row)
    save(rows,'associations')

def sensitivity(x):
    cases=[]
    for reviews in [0,10,30,50,100]:
        for score in [75,80,85]:
            for cutoff in [.5,1]:
                d=x[(x.User_Count>=reviews)&x.relative.notna()&x.user100.notna()]
                good=d.user100>=score
                cases.append(dict(reviews=reviews,score=score,ratio_lt=cutoff,n=len(d),high=good.sum(),
                                  flagged=(good&(d.relative<cutoff)).sum(),
                                  rho=d[['user100','Global_Sales']].rank().corr().iloc[0,1]))
    save(cases,'sensitivity')
    rows=[]
    for field in ['user100','Critic_Score','gap']:
        for present,d in x.groupby(x[field].notna()):
            rows.append(dict(field=field,present=present,n=len(d),mean_m=d.Global_Sales.mean(),
                             median_m=d.Global_Sales.median(),median_year=d.Year_of_Release.median()))
    save(rows,'selection')
    save([dict(field=c,n=x[c].count(),mean=x[c].mean(),**{f'p{q}':x[c].quantile(q/100)
            for q in [0,10,25,50,75,90,99,100]}) for c in ['Global_Sales','gap','user100','Critic_Score']],'distribution')

def trends(x):
    r=pd.read_csv(DATA/'regional.csv',keep_default_na=False).merge(x,on='release_id',validate='many_to_one')
    r['period']=pd.cut(r.Year_of_Release,[1969,1999,2009,2016],labels=['through 1999','2000-09','2010-16'])
    rows=[]
    for (period,region),d in r.groupby(['period','region'],observed=True):
        p=d.groupby('Platform').units_m.sum()
        g=d.groupby('Genre').units_m.sum()
        rows.append(dict(period=period,region=region,n=len(d),m=p.sum(),leader=p.idxmax(),
                         leader_share=p.max()/p.sum(),rpg_share=g['RPG']/p.sum()))
    save(rows,'periods')

def main():
    x=pd.read_csv(DATA/'releases.csv',keep_default_na=False,na_values=[''])
    associations(x)
    sensitivity(x)
    trends(x)

if __name__=='__main__':
    main()
