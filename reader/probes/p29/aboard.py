# the sea aboard another ship: followed, left, followed again; and the same game with never a snapshot asked: the same log, places and save?
import sys,json; sys.path.insert(0,'.')
from datetime import datetime
from freesail.api import queries
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import destination
from tests.test_brains import put
def go(ask):
    w=make_world(7,"data/ships/frigate-36.yaml",Scenario(sea=True,wind_from_deg=200.,wind_speed_kn=22.,region="channel-west",position={"lat_deg":49.5,"lon_deg":-5.5},start_time=datetime(1805,6,12,10,0),ship_heading_deg=90.))
    p=destination(w.position,60.,500.); put(w,"merchant brig","britain",{"lat_deg":p.lat_deg,"lon_deg":p.lon_deg},"bound for the Start","bound for the Start",name="X"); w.run(70); out=[]
    for who in ('the ship','X','the ship','X'):
        w.follow(who)
        for _ in range(3):
            w.run(15)
            if ask: s=queries.snapshot(w)['seaway']; out.append((w.clock.tick,who,None if s is None else {k:round(v,4) for k,v in list(s['motion'].items())[:4]},None if s is None else round(s['trains']['sea']['m'],3)))
    return w,out
a,o=go(True); b,_=go(False); [print(x) for x in o]
L=lambda w:{k:[(e.tick,e.kind,e.text) for e in h.log.all()] for k,h in w.hulls.items()}
S=lambda w:json.dumps({k:v for k,v in w.save().items()},sort_keys=True,default=str)
print('hulls',list(a.hulls),'logs same',L(a)==L(b),'places same',[(h.position.lat_deg,h.position.lon_deg) for h in a.hulls.values()]==[(h.position.lat_deg,h.position.lon_deg) for h in b.hulls.values()],'saves same',S(a)==S(b))
x,y=[json.loads(S(w)) for w in(a,b)]; print('differ in',[k for k in x if x[k]!=y.get(k)]); 
c,_=go(False); z=json.loads(S(c)); print('two never asked differ in',[k for k in y if y[k]!=z.get(k)])
