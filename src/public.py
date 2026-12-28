"""Package only original summary calculations for Tableau Public."""
from pathlib import Path
from urllib.parse import quote
import pandas as pd
from xml.etree import ElementTree as ET
import workbook as w

out=Path('tableau/public')
out.mkdir(exist_ok=True)
x=w.read('releases')
a=w.read('01_affinity')
p=w.read('10_portfolios').head(10)
g=x.groupby('Genre')
summary=g.agg(Millions=('Global_Sales','sum'),Releases=('release_id','size'),
              Median=('Global_Sales','median'),Players=('user100','mean'),Critics=('Critic_Score','mean'),
              Paired=('gap','count'),Gap=('gap','mean'),Eligible=('eligible','sum'))
summary['Coverage']=100*g.user100.count()/summary.Releases
summary['Flagged']=x.quadrant.eq('High / below median').groupby(x.Genre).sum()
recent=x[x.Year_of_Release.between(2010,2016)].groupby('Genre').Global_Sales.sum()
summary['Recent']=100*recent/recent.sum()
summary['Share']=100*summary.Millions/summary.Millions.sum()
for region in ['NA','EU','JP','Other']:
    z=a[a.region==region].set_index('Genre')
    summary[region+'Percent']=z.share*100
    summary[region+'Index']=z.affinity
assert summary.Paired.min()>=30 and summary.Flagged.sum()==129
summary.round(3).to_csv(out/'Genres.csv')
p=p.assign(Percent=p.share*100).rename(columns={'genre_hhi':'GenreHHI','platform_hhi':'DeviceHHI','mean_m':'Average'})
p.Publisher=p.Publisher.replace({'Sony Computer Entertainment':'Sony CE','Electronic Arts':'EA','Konami Digital Entertainment':'Konami','Take-Two Interactive':'Take-Two','Namco Bandai Games':'Namco Bandai'})
p[['Publisher','Percent','GenreHHI','DeviceHHI','Average']].round(3).to_csv(out/'Publishers.csv',index=False)
w.pages={}
def page(name,items,by='Genre'):
    w.pages[name]=[('Genres' if by=='Genre' else 'Publishers',label,by,metric) for label,metric in items]
page('01Overview',[('Worldwide sales   /   millions of units','Millions'),('Share of units   /   2010–16 releases (%)','Recent'),('Releases   /   title and platform','Releases'),('Median sales per release   /   millions','Median')])
page('02Markets',[('Japan   /   share of units (%)','JPPercent'),('North America   /   share of units (%)','NAPercent'),('Europe   /   share of units (%)','EUPercent'),('Japan   /   relative to global mix (×)','JPIndex')])
page('03Reception',[('Player ratings   /   mean of 100','Players'),('Critic ratings   /   mean of 100','Critics'),('Reviews   /   player coverage (%)','Coverage'),('High scores with below-median sales   /   count','Flagged')])
page('04Publishers',[('Worldwide unit share   /   %','Percent'),('Average units per release   /   millions','Average'),('Genre concentration   /   HHI','GenreHHI'),('Platform concentration   /   HHI','DeviceHHI')],'Publisher')
w.D=out
root=w.generate(public=True)
tag=w.tag
notes=[
'Market overview     /     8.92B units     •     16,715 releases     •     11,562 title names     •     579 publishers',
'Regional mix     /     RPGs account for 27.4% of Japanese sales, 2.61 times their global share.',
'Player reception     /     129 of 2,392 eligible releases scored at least 80 but sold below their peer median.',
'Publisher strategy     /     Higher concentration means greater dependence on fewer genres or platforms.']
for i,d in enumerate(root.findall('./dashboards/dashboard')):
    d.find('size').attrib.update(minwidth='1060',maxwidth='1060',minheight='660',maxheight='660')
    zones=d.find('zones')
    for j,z in enumerate(zones):
        z.set('y',str(13500+42500*(j//2)))
        z.set('h','41000')
        z.set('show-title','true')
    charts=list(zones)
    zones.clear()
    layout=tag(zones,'zone',id=6,type_v2='layout-basic',x=0,y=0,w=100000,h=100000)
    layout.extend(charts)
    banner=tag(layout,'zone',id=5,type_v2='text',type='text',x=0,y=0,w=100000,h=12000)
    txt=tag(banner,'formatted-text')
    tag(txt,'run',fontsize=13,bold='true',fontcolor='#10364e').text=notes[i]+'\n'
    tag(txt,'run',fontsize=10,fontcolor='#466478').text=['Select a bar at top left to filter. Click again to reset.','Each market sums to 100%. An index of 1 means parity.','30+ reviews and 10+ releases in the same genre, platform and year.','Ten largest publishers by worldwide unit sales.'][i]+'     •     VGChartz / Metacritic via Rush Kirubi, Dec 2016'
    style=tag(banner,'zone-style')
    tag(style,'format',attr='background-color',value='#102e41')
    tag(style,'format',attr='padding',value='10')
    for run in txt:
        run.set('fontcolor','#ffffff' if run.get('bold') else '#97e2da')
for c in root.findall('.//connection'):
    c.set('directory','Data')
for i,s in enumerate(root.findall('./worksheets/worksheet')):
    s.find('.//run').attrib.update(fontcolor='#10364e',fontsize='12',bold='true')
    s.find('./table/style/style-rule/format').set('value','#f5f9fa')
    s.find('.//pane/style/style-rule/format').set('value','#157e80' if i%4!=3 else '#d08426')
    rule=s.find('.//pane/style/style-rule')
    rule.find('format').set('attr','mark-color')
    tag(rule,'format',attr='mark-labels-show',value='true')
    tag(rule,'format',attr='mark-labels-cull',value='true')
    tag(tag(s.find('./table/style'),'style-rule',element='axis'),'format',attr='display',scope='cols',field=s.find('.//cols').text,value='false',**{'class':'0'})
    tag(s.find('.//encodings'),'text',column=s.find('.//cols').text)
for win in root.findall('./windows/window'):
    if win.get('class')=='dashboard':
        win.set('maximized','true')
        vp=tag(win,'viewpoints')
        for item in w.pages[win.get('name')]:
            tag(tag(vp,'viewpoint',name=item[1]),'zoom',type='entire-view')
    else:
        win.set('hidden','true')
windows=root.find('windows')
dashwins=windows.findall("window[@class='dashboard']")
for win in dashwins[1:]:
    win.attrib.pop('maximized',None)
actions=ET.Element('actions')
root.insert(1,actions)
for i,(name,items) in enumerate(w.pages.items()):
    src,title,field,metric=items[0]
    for mode in ['highlight','filter']:
        action=tag(actions,'action',name=f'[Action{i}{mode}]',caption=mode.title()+' '+field)
        if mode=='highlight':
            tag(action,'activation',type='on-hover',auto_clear='true')
            tag(action,'source',dashboard=name,type='sheet')
            cmd=tag(action,'command',command='tsc:brush')
            tag(cmd,'param',name='field-captions',value=field)
        else:
            tag(action,'activation',type='on-select',auto_clear='true')
            tag(action,'source',dashboard=name,type='sheet',worksheet=title)
            expr='tsl:'+quote(name)+'?'+quote(f'[{src}].[{field}]')+f'~s0=<[{field}]~na>'
            tag(action,'link',caption='Select '+field,delimiter=',',escape=chr(92),expression=expr,include_null='true',multi_select='true',url_escape='true')
            cmd=tag(action,'command',command='tsc:tsl-filter')
            tag(cmd,'param',name='exclude',value=title)
        tag(cmd,'param',name='target',value=name)
# Keep rich display labels separate from Tableau Server worksheet identifiers.
names = {label: source + metric for items in w.pages.values()
         for source, label, _, metric in items}
for element in root.iter():
    for attr in ('name', 'worksheet', 'value'):
        if element.get(attr) in names:
            element.set(attr, names[element.get(attr)])
ET.indent(root)
ET.ElementTree(root).write(out/'Summary.twb',encoding='utf-8',xml_declaration=True)
