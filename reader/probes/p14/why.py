import sys; sys.path[:0]=[".","tests"]
exec(open("/tmp/probes/p10/seeds.py").read().split("put=B.Business._put")[0])
from freesail.world.captains import Planner, read_intent
from freesail.world.brains import _plan_of_legs
from freesail.world.ships import land_crossing
from freesail.world.geo import Position, bearing_and_distance as bd
w=make_world(7,"data/ships/topsail-schooner.yaml",Scenario(ports=ids,**(sc0|dict(business="off")))); P=w.ports.ports; pl=Planner(w)
for a,b in ((Position(50.4,-2.9),"st-malo"),(Position(50.2,-1.2),"st-malo"),("portsmouth","st-malo"),("st-malo","weymouth"),("st-malo","st-peter-port")):
    s=a if isinstance(a,Position) else P[a].anchorage.position; legs=_plan_of_legs(pl.legs_for(read_intent(w,"bound for "+P[b].name),s,departing="" if isinstance(a,Position) else a))
    print("==",a,b,land_crossing(w,s,legs)); q=s
    for l in legs:
        if len(l)>1 and isinstance(l[1],Position): print("   %.3f %.3f %.1f nm %s"%(l[1].lat_deg,l[1].lon_deg,bd(q,l[1])[1]/1852,"CROSSES" if land_crossing(w,q,[l]) else ""),str(l[2])[:40] if len(l)>2 else ""); q=l[1]
