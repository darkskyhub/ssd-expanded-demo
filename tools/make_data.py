# Builds data/boards.json for the expanded demo from the pitch table (table_rows.json) and the pitch geometry (master.py).
import json,re,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import map_gen as M
from demo_content import ZONES,KNOW
rows=json.load(open('table_rows.json'))
def slugify(n): return re.sub(r'[^a-z0-9]+','-',n.lower()).strip('-')
# names in the pitch table -> (display name, geometry key, slug)
DROP={'Leadville','Narrabri'}   # not on the road: the live Saturn list has three boards
SATURN={ # real boards, from the app data
 'Binnaway':dict(name='Deringulla Bridge',slug='saturn-deringulla-bridge',lat=-31.3880,lon=149.3281,km=41,leg='east',eclipse='Total 1m09s',label='Deringulla Bridge, Binnaway road',note='Beside the Binnaway road, close to the edge of the path of totality, so the total phase is short.',live=[('saturn-binnaway-road','Open the Saturn card in the app')]),
 'Oxley Highway (est.)':dict(name='Oxley and Newell Highway rest area',slug='saturn-oxley-newell-rest-area',lat=-31.2482,lon=149.30817,km=34,leg='newengland',eclipse='Partial',label='Oxley and Newell Highway rest area, east of Coonabarabran',note='Just east of Coonabarabran, outside the northern edge of the path of totality.',live=[('saturn-newell-north','Open the Saturn card in the app')]),
 'Gulargambone':dict(name='Camkeena Rest Area',slug='saturn-camkeena-rest-area',lat=-31.3692,lon=149.2771,km=40,leg='south',eclipse='Total 1m22s',label='Camkeena Rest Area, Newell Highway south',note='On the Newell Highway south of Coonabarabran, inside the path of totality but close to its edge.',live=[('saturn-newell-south','Open the Saturn card in the app')]),
}
LLK={'Binnaway':'Binnaway','Weetaliba':'Weetaliba','Dunedoo':'Dunedoo','Birriwa':'Birriwa','Gulgong':'Gulgong','Ulan':'Ulan','Mudgee':'Mudgee','Lithgow':'Lithgow','Katoomba':'Katoomba','Penrith':'Penrith','Western Sydney Airport':'WSI','Tooraweenah':'Tooraweenah','Gilgandra':'Gilgandra','Dubbo':'Dubbo','Peak Hill':'Peak Hill','Parkes (the Dish)':'Parkes','Forbes':'Forbes','West Wyalong':'West Wyalong','Wee Waa':'Wee Waa','Bellata':'Bellata','Moree':'Moree','Goondiwindi (QLD)':'Goondiwindi','Bugaldie':'Bugaldie','Baradine':'Baradine','Nebea':'Nebea','Coonamble':'Coonamble','Walgett':'Walgett','Lightning Ridge (spur)':'Lightning Ridge','Brewarrina':'Brewarrina','Bourke':'Bourke','Nyngan':'Nyngan','Cobar':'Cobar','Wilcannia':'Wilcannia','Nombi':'Nombi','Gunnedah':'Gunnedah','Tamworth (Westdale)':'Tamworth (Westdale)','Uralla':'Uralla','Walcha (spur)':'Walcha','Armidale':'Armidale','Glen Innes':'Glen Innes','Port Macquarie Observatory (spur)':'Port Macquarie','Merriwa':'Merriwa','Denman':'Denman','Jerrys Plains':'Jerrys Plains','Singleton':'Singleton','Cessnock':'Cessnock','Newcastle Airport':'Newcastle Airport'}
CLEAN={'Parkes (the Dish)':'Parkes (the Dish)','Lightning Ridge (spur)':'Lightning Ridge','Walcha (spur)':'Walcha','Port Macquarie Observatory (spur)':'Port Macquarie Observatory','Goondiwindi (QLD)':'Goondiwindi (QLD)','Tamworth (Westdale)':'Tamworth (Westdale)'}
# which object each board shows (zone id) and which full card it links to
def obj_for(shows,name):
    s=shows.lower()
    if s.startswith('saturn'): return 'saturn'
    if s.startswith('uranus'): return 'uranus'
    if s.startswith('neptune'): return 'neptune'
    if s.startswith('pluto and kuiper'): return 'pluto'
    if s.startswith('pluto'): return 'pluto'
    if 'beyond makemake' in s: return 'makemake'
    if 'new horizons region' in s: return 'nh-region'
    if s.startswith('kuiper belt (outer'): return 'kuiper'
    if s.startswith('sedna'): return 'sedna'
    if 'scattered disc' in s: return 'scattered'
    if s.startswith('approach'): return 'approach'
    if s.startswith('termination shock'): return 'termination-shock'
    if s.startswith('heliosheath'): return 'heliosheath'
    if s.startswith('heliopause'): return 'heliopause'
    if s.startswith('interstellar'): return 'interstellar-space'
    raise SystemExit('unmapped '+shows)
PAGE_OF={'termination-shock':'termination-shock','heliopause':'heliopause','interstellar-space':'interstellar-space'}
LIVE_SLUG={ # existing outer boards -> object cards in the current app
 'Weetaliba':[('uranus-coolah','Open the Uranus card in the app')],'Dunedoo':[('neptune-dunedoo','Open the Neptune card in the app')],'Birriwa':[('pluto-birriwa-gulgong','Open the Pluto card in the app')],
 'Gulgong':[('neptune-gulgong','Open the Neptune card in the app')],'Ulan':[('uranus-ulan','Open the Uranus card in the app')],'Tooraweenah':[('uranus-tooraweenah','Open the Uranus card in the app')],
 'Gilgandra':[('neptune-gilgandra','Open the Neptune card in the app')],'Dubbo':[('pluto-dubbo','Open the Pluto card in the app')],'Wee Waa':[('uranus-wee-waa','Open the Uranus card in the app')],
 'Bellata':[('neptune-bellata','Open the Neptune card in the app'),('pluto-bellata','Open the Pluto card in the app')],'Nombi':[('uranus-nombi','Open the Uranus card in the app')],'Gunnedah':[('neptune-gunnedah','Open the Neptune card in the app')],
 'Tamworth (Westdale)':[('pluto-tamworth-westdale','Open the Pluto card in the app')],'Merriwa':[('pluto-merriwa','Open the Pluto card in the app')]}
objects={}
objects.update({'saturn':dict(title='Saturn',short='Saturn'),'uranus':dict(title='Uranus',short='Uranus'),'neptune':dict(title='Neptune',short='Neptune'),'pluto':dict(title='Pluto',short='Pluto')})
for k,v in ZONES.items(): objects[k]=dict(v,short=v['title'])
for k in KNOW: objects[k['page']]={kk:vv for kk,vv in k.items() if kk not in('credits',)}
objects['termination-shock']['short']='Termination shock'
boards=[]
for r in rows:
    if r['name'] in DROP: continue
    n=r['name']
    if n in SATURN:
        s=SATURN[n]; km=s['km']; b=dict(slug=s['slug'],object='saturn',name=s['name'],home_label=s['name'],label=s['label'],note=s['note'],maps=s['name']+' NSW',lat=s['lat'],lon=s['lon'],status='existing',leg=s['leg'],km=km,au=round(km/3.9368,1),shows='Saturn',eclipse_text=s['eclipse'],page=None,photo=None,live_links=s['live'])
        boards.append(b); continue
    ob=obj_for(r['shows'],n)
    lat,lon=M.LL[LLK[n]]
    nm=CLEAN.get(n,n)
    slug=slugify(nm.replace('(QLD)','').replace('(the Dish)','the dish') if False else nm)
    ecl=r['eclipse']
    if ecl.startswith('Total'): ecl=ecl
    elif ecl=='Path edge': ecl='Edge of the path, a short partial or very short total'
    if r['name']=='Bellata': ob='neptune'
    z=objects.get(ob,{})
    shows=r['shows']
    if ob=='pluto' and 'Kuiper' in shows: shows='Pluto and the Kuiper Belt'
    if n=='Bellata': shows='Neptune and Pluto'
    if n=='Coonamble': shows='Pluto, today'
    page=PAGE_OF.get(ob)
    if n=='Nyngan': page='new-horizons'; ob='scattered'
    if n in('Peak Hill','Walgett','Moree'): page='new-horizons'
    note=''
    if n=='Parkes (the Dish)': note='CSIRO Parkes Observatory, the Dish.'
    if n=='Newcastle Airport' or n=='Western Sydney Airport': note='An airport board welcomes arriving visitors, who can start at the heliopause and travel inward.'
    if n=='Wilcannia': note='Voyager 1 is about 26 km further along the Drive.'
    if n=='Port Macquarie Observatory (spur)': note='A spur from Walcha.'
    if n=='Nyngan': note='New Horizons is at this distance today, 66.2 AU.'
    if n=='Armidale': note='Voyager 2 crossed the termination shock at 84 AU.'
    if n=='Jerrys Plains': note='Between the two Voyager crossings of the termination shock.'
    if n=='Lightning Ridge (spur)': note='A spur from Walgett.'
    if n=='Walcha (spur)': note='A spur from Uralla.'
    b=dict(slug=slug,object=ob,name=nm,home_label=nm,label=nm,note=note,maps=nm+' NSW',lat=lat,lon=lon,status=r['status'].lower(),leg=r['leg'],km=r['km'],au=r['au'],shows=shows,eclipse_text=ecl,page=page,photo=None,live_links=[{'slug':a,'text':t} for a,t in LIVE_SLUG.get(n,[])] and [(a,t) for a,t in LIVE_SLUG.get(n,[])])
    if n=='Bellata': b['label']='Bellata, on the Newell Highway'
    if n=='Weetaliba': b.update(slug='weetaliba',label='Weetaliba, Warrumbungle Way',note='On the Warrumbungle Way, halfway between Coolah and Binnaway.',photo_live='objects/photos/uranus-coolah.svg')
    boards.append(b)
# order within each leg by km
LEGORDER=['east','south','north','west','farwest','newengland','hunter']
PH={'gunnedah':'neptune-gunnedah','dubbo':'pluto-dubbo','saturn-oxley-newell-rest-area':'saturn-newell-north'}
for b in boards:
    if b['slug'] in PH: b['photo_live']='objects/photos/%s.svg'%PH[b['slug']]
boards.sort(key=lambda b:(LEGORDER.index(b['leg']),b['km']))
cred={}
for k in KNOW:
    for ck,cv in k['credits'].items(): cred[ck]=list(cv)
out=dict(version=1,scale='1:38,000,000',notes='Proposed, demonstration only. Add a board by adding an entry to boards, with a leg, km and AU. Add a photo by dropping photos/<slug>.jpg. Rebuild with build_demo.py.',legs=[dict(id=a,name=b,description=c) for a,b,c in __import__('build_demo').LEGS],objects=objects,boards=boards,credits=cred)
os.makedirs('data',exist_ok=True)
json.dump(out,open('data/boards.json','w'),indent=1,ensure_ascii=False)
print(len(boards),'boards',sum(1 for b in boards if b['status']=='existing'),'existing')
