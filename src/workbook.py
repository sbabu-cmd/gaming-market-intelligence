"""Generate a local, unpackaged Tableau XML draft. Desktop QA required."""
from pathlib import Path
from xml.etree import ElementTree as ET
import pandas as pd

D=Path('data/processed')
def read(name):
    return pd.read_csv(D/(name+'.csv'),keep_default_na=False,na_values=[''])

def exports():
    x=read('releases')
    r=read('regional').merge(x,on='release_id',validate='many_to_one')
    r['local_share']=r.groupby(['region','Genre']).units_m.transform('sum')/r.groupby('region').units_m.transform('sum')
    r['location_quotient']=r.local_share/(r.groupby('Genre').units_m.transform('sum')/r.units_m.sum())
    # Avoid exposing additive global sales at the market grain.
    r.drop(columns='Global_Sales').to_csv(D/'markets.csv',index=False)
    x['gap_bin']=(x.gap//5*5).astype('Int64').astype('string')
    x['release_label']=x.Name+' / '+x.Platform+' #'+x.release_id.astype(str)
    x['period']=x.Year_of_Release.astype('Int64').astype('string')
    x.to_csv(D/'catalog.csv',index=False)
    read('10_portfolios').head(12).to_csv(D/'leaders.csv',index=False)
    w=read('08_watchlist').head(12).copy()
    w['release_label']=w.Name+' / '+w.Platform
    w.to_csv(D/'shortlist.csv',index=False)

# Source, title, rows, columns, optional detail, optional colour
pages={
'01 Executive overview':[
('catalog','Genre · million units','Genre','Global_Sales'),
('catalog','Platform · million units','Platform','Global_Sales'),
('markets','Regional volume · millions','region','units_m'),
('catalog','Release cohorts · million units','Global_Sales','period')],
'02 Regional markets':[
('markets','Genre share · fraction','Genre','region',None,'local_share'),
('markets','Relative affinity · 1 means parity','Genre','region',None,'location_quotient'),
('markets','Platform units · millions','Platform','region',None,'units_m'),
('03_publishers','Publisher concentration · HHI','region','hhi')],
'03 Consumer reception':[
('catalog','Users vs critics · points','user100','Critic_Score','release_label'),
('catalog','Log10 million units vs users','log_sales','user100','release_label'),
('catalog','User minus critic · 5 point bins','release_id','gap_bin'),
('shortlist','Lowest sales ratios · screened sample','release_label','relative')],
'04 Publisher strategy':[
('leaders','Global share · fraction','Publisher','share'),
('leaders','Genre concentration · 0 to 1','Publisher','genre_hhi'),
('leaders','Platform concentration · 0 to 1','Publisher','platform_hhi'),
('leaders','Mean million units per release','Publisher','mean_m')]}
dim=set('Name Platform Genre Publisher Developer Rating quadrant region period gap_bin release_label'.split())
def tag(parent,key,**attrs):
    return ET.SubElement(parent,key,{k.replace('_','-'):str(v) for k,v in attrs.items()})

def generate(public=False):
    if not public: exports()
    root=ET.Element('workbook',{'version':'9.0','source-build':'9.0.0','original-version':'9.0','xmlns:user':'http://www.tableausoftware.com/xml/user'})
    sources=tag(root,'datasources')
    sheets=tag(root,'worksheets')
    dashboards=tag(root,'dashboards')
    columns={}
    for src in sorted({s[0] for page in pages.values() for s in page}):
        data=read(src)
        ds=tag(sources,'datasource',name=src,inline='true',version='9.0')
        conn=tag(ds,'connection',directory='../data/processed',filename=src+'.csv',**{'class':'textscan','server':''})
        rel=tag(conn,'relation',name=src+'.csv',table='['+src+'.csv]',type='table')
        cols=tag(rel,'columns',header='yes',separator=',')
        columns[src]={}
        for i,f in enumerate(data):
            dtype='string' if f in dim else ('integer' if data[f].dtype.kind in 'iu' else 'real')
            tag(cols,'column',datatype=dtype,name=f,ordinal=i)
            attr=dict(datatype=dtype,name='['+f+']',role='dimension' if f in dim else 'measure',type='nominal' if f in dim else 'quantitative')
            columns[src][f]=attr
            tag(ds,'column',**attr)
    for page,items in pages.items():
        dash=tag(dashboards,'dashboard',name=page)
        tag(dash,'style')
        tag(dash,'size',minwidth=1360,maxwidth=1360,minheight=860,maxheight=860)
        zones=tag(dash,'zones')
        for i,item in enumerate(items):
            src,title,y,x,detail,color=(list(item)+[None,None])[:6]
            tag(zones,'zone',id=i+1,name=title,x=1000+49500*(i%2),y=1000+49500*(i//2),w=48500,h=48500)
            sheet=tag(sheets,'worksheet',name=title)
            tag(tag(tag(sheet,'layout-options'),'title'),'formatted-text').append(ET.fromstring('<run>'+title+'</run>'))
            table=tag(sheet,'table')
            view=tag(table,'view')
            tag(tag(view,'datasources'),'datasource',name=src)
            deps=tag(view,'datasource-dependencies',datasource=src)
            fields=[f for f in [x,y,detail,color] if f]
            for f in fields:
                tag(deps,'column',**columns[src][f])
            refs={}
            for f in fields:
                agg='none' if f in dim else 'cnt' if f=='release_id' else 'sum' if f in ['units_m','Global_Sales'] else 'avg'
                ref='['+agg+':'+f+':'+('nk' if f in dim else 'qk')+']'
                tag(deps,'column-instance',column='['+f+']',derivation={'none':'None','cnt':'Count','sum':'Sum','avg':'Avg'}[agg],name=ref,pivot='key',type=columns[src][f]['type'])
                refs[f]='['+src+'].'+ref
            tag(view,'aggregation',value='true')
            style=tag(table,'style')
            tag(tag(style,'style-rule',element='worksheet'),'format',attr='background-color',value='#102337')
            pane=tag(tag(table,'panes'),'pane',selection_relaxation_option='selection-relaxation-allow')
            tag(pane,'view')
            tag(pane,'mark',**{'class':'Circle' if detail else 'Square' if color else 'Bar'})
            enc=tag(pane,'encodings')
            if detail:
                tag(enc,'lod',column=refs[detail])
            if color:
                tag(enc,'color',column=refs[color])
            else:
                tag(tag(tag(pane,'style'),'style-rule',element='mark'),'format',attr='color',value='#20BBA8')
            tag(table,'rows').text=refs[y]
            tag(table,'cols').text=refs[x]
    windows=tag(root,'windows',source_height=860)
    for group,kind in [(sheets,'worksheet'),(dashboards,'dashboard')]:
        for node in group:
            tag(windows,'window',name=node.get('name'),**{'class':kind})
    if public: return root
    ET.indent(root)
    ET.ElementTree(root).write('tableau/Intelligence.twb',encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    generate()
