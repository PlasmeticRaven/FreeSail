import sys; sys.path[:0]=[".","tests"]
exec(open("/tmp/probes/p10/seeds.py").read().split("put=B.Business._put")[0])
from freesail.world.captains import Planner, read_intent
from freesail.world.brains import _plan_of_legs
from freesail.world.ships import land_crossing
from freesail.world.geo import Position, bearing_and_distance as bd
w=make_world(7,"data/ships/topsail-schooner.yaml",Scenario(ports=ids,**(sc0|dict(business="off")))); P=w.ports.ports; pl=Planner(w); b=B.Business(w,1.0)
def ok(s,dep=""):
    legs=_plan_of_legs(pl.legs_for(read_intent(w,"bound for St Malo"),s,departing=dep)); return not land_crossing(w,s,legs)
print("seven",[ (q,ok(Position(*q))) for q in ((48.9,-2.9),(49.3,-2.9),(49.6,-2.9),(48.95,-2.4),(49.9,-2.4),(50.2,-1.2),(50.4,-2.9))])
print("ports",{a:ok(P[a].anchorage.position,a) for a in ids if a!="st-malo"})
first=b._approach(P["st-malo"])[0][1]; n=k=0; W=[0,0]
for i in range(12):
    e=[p for p in b._edge_points(first) if not land_crossing(w,p,[("to",first,"x")])][:4]
    n+=1; k+=any(ok(p) for p in e)
print("edge draws that give a ship",k,"of",n)
