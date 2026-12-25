import sys; sys.path.insert(0,sys.argv[1]); from fleet import *
from tests.test_brains import world_at
from freesail.api import queries, viewer_ships
import json,hashlib,copy
from freesail.world import crews
n=int(sys.argv[2])
def go(most):
    w=world_at(49.5,-5.5); w.run(60); fleet(w,n,cap={4:3,6:4,12:12}[n]); h=hashlib.sha256(); served=[]
    for t in range(75):
        w.run(1)
        if most!="none" and t%3==0:
            s=queries.snapshot(w,most)["ships"]; served.append(len(s))
            if t%30==0:
                for x in s: viewer_ships.graph_of(w,x["key"],most)
        for v in w.vessels.vessels:
            c=v.crew; p=v.position
            h.update(repr((v.id,p.lat_deg,p.lon_deg,c is not None and getattr(c,"awake",0),c is not None and c.ship and getattr(c.position,"lat_deg",0))).encode())
        h.update(repr((w.position.lat_deg,w.position.lon_deg,w.ship.heading,w.ship.heel if hasattr(w.ship,"heel") else 0)).encode())
    ls=[w.log]+[v.crew.log for v in w.vessels.vessels if v.crew is not None and hasattr(getattr(v.crew,"log",None),"digest")]
    return h.hexdigest()[:12],hashlib.sha256(repr([l.digest() for l in ls]).encode()).hexdigest()[:12],len(ls),len(crews.crewed(w)),(min(served),max(served)) if served else None
base=go("none"); print(n,"unserved",base)
for m in (None,int(sys.argv[3])):
    r=go(m); print(n,"most",m,"same" if r[:4]==base[:4] else "DIFFERS",r)
