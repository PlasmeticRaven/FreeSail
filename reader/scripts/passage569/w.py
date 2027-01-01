import sys,os,math,collections,time,re,json; sys.path.insert(0,os.getcwd())
from datetime import datetime,timedelta
from tests.test_captains import Scenario
from tests.test_captains import make_world
from freesail.world import crews as K
from freesail.world import captains as C
from freesail.world.geo import destination,bearing_and_distance,Position
PORTS={ # port: (region kw, start of her, the player's, nation)
 'brest':(dict(region='channel-west',ports=['falmouth','plymouth','brest']),(48.263,-4.85),(48.20,-5.02),'france'),
 'plymouth':(dict(region='channel-west',ports=['falmouth','plymouth','brest']),(50.15,-4.35),(50.08,-4.42),'britain'),
 'falmouth':(dict(region='channel-west',ports=['falmouth','plymouth','brest']),(49.95,-4.95),(49.90,-5.02),'britain')}
def make(port,frm,kn,hour,ships,at=None,you=None,seed=7,gust=0.0,nation=None,day=14,**kw):
    k,p,y,n=PORTS[port]; p=at or p; y=you or y; n=nation or n
    sc=Scenario(start_time=datetime(1805,6,day,hour,0),wind_from_deg=frm,wind_speed_kn=kn,gustiness=gust,variability=gust,position={'lat_deg':y[0],'lon_deg':y[1]},crewed={'cap':4,'range_nm':40.0},**{**k,**kw})
    w=make_world(seed,'data/ships/frigate-36.yaml',sc); w.submit('set plain sail'); w.submit('heave to')
    from freesail.agents import director as D
    for i,(desc,name,intent) in enumerate(ships):
        q=(p[0]+i*.006,p[1]); dm=lambda v,a,b: f"{int(abs(v))} {abs(v)%1*60:.2f} {a if v>=0 else b}"
        r=w.world_order(f'ship: a {desc} "{name}" of {n.title()} at {dm(q[0],"N","S")} {dm(q[1],"E","W")}, bound for {port.title()}, intent: {intent}','the test')
        if r.data.get('result')!='done': print('??',r.text[:300])
    w.run(70); return w
KINDS=(('bearing',r'\bbearing of|^A bearing|bore '),('fix',r'\b[Ff]ix\b'),('hand lead',r'fathoms? by the|By the (mark|deep)|[Bb]y the (mark|deep)|No bottom|fathoms'),('log',r'knots'),('sail in',r'^(Took in|Taking in|Reefed|Furled|Clewed up|Hauled down|Brailed)|taken in'),('anchor',r'[Aa]nchor'),('ground',r'aground|took the ground|struck|strikes'))
def hull(w,name): 
    v=w.vessels.find(name); return v,v.crew
def report(w,name,port,show=0,since=0):
    v,h=hull(w,name)
    if h is None: print('   ',name,'no hull',v.done); return
    n=collections.Counter(e.kind for e in h.log if e.tick>=since)
    T=[e for e in h.log if e.tick>=since]
    bt=[e.tick for e in T if "'bearings'" in str(e.actor) or 'bearings' in str(e.actor)]
    ld=[e.tick for e in T if e.kind in('lead.cast','sounding','lead') or re.search(r'fathom|No bottom',e.text) and 'lead' in (e.kind+e.text).lower()]
    c=h.captain; P=Position(*[h.position.lat_deg,h.position.lon_deg]); 
    port_=c._port_of(c.intent.destination) if c.intent else None; rd=None
    try: rd=bearing_and_distance(h.position,port_.outer_road.position)[1]/1852
    except Exception as e: rd=None
    print(f'   {name}: state {c.state}; {"at anchor" if h.at_anchor else "under way"}; road {rd and round(rd,2)} nm; lines {len(T)}; ')
    print('      kinds',{k:x for k,x in n.most_common(45)})
    return T
def run(w,name,hours,stop=True):
    t=0
    while t<hours*3600:
        w.run(300); t+=300; v,h=hull(w,name)
        if v.done or h is None: break
        if stop and h.at_anchor and t>1800: w.run(900); break
