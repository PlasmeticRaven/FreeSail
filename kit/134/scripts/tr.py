# every port's own tracks read by the land's guard
from tests.test_ports import CARRICK_ROAD, world_at
from freesail.world.captains import Planner
from freesail.world.ships import land_crossing
w=world_at(CARRICK_ROAD, chart="atlantic-east"); pl=Planner(w); n=0; bad={}
for pid,port in sorted(w.dealings.ports.items()):
    for t in ("to_sea","from_sea","in"):
        L=pl._port_track(port,t)
        if len(L)<2: continue
        n+=1; x=land_crossing(w,L[0].position,[("to",l.position,l.words) for l in L[1:]])
        if x: bad[(pid,t)]=x
print("tracks",n,"crossing by the guard",len(bad)); [print("  ",k,v) for k,v in list(bad.items())[:20]]
