import sys; sys.path[:0]=[".","tests"]
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.captains import Planner, read_intent
from freesail.world.brains import _plan_of_legs
from freesail.world.ships import land_crossing, to_first_anchor
ids="alderney poole portsmouth st-helier st-malo st-peter-port weymouth".split()
w=make_world(7,"data/ships/topsail-schooner.yaml",Scenario(start_time=datetime(1805,6,12,10,0),position={"lat_deg":49.9,"lon_deg":-2.4},region="channel-mid",nation="britain",ports=ids)); pl=Planner(w); P=w.ports.ports
def go(a,b):
    legs=_plan_of_legs(pl.legs_for(read_intent(w,"bound for "+P[b].name),P[a].anchorage.position,departing=a)); legs=to_first_anchor(legs); r=land_crossing(w,P[a].anchorage.position,legs); k=[i for i in range(1,len(legs)+1) if land_crossing(w,P[a].anchorage.position,legs[:i])]; at=k[0]-1 if k else None; return (r or "CLEAR"),(str(legs[at-1][1]) if at else ""),"leg %s of %d"%(at,len(legs))
for a,b in [("st-malo",x) for x in ids if x!="st-malo"]+[(x,"st-malo") for x in ids if x!="st-malo"]+[("st-helier",x) for x in ids if x not in("st-malo","st-helier")]:
    try: print(a,"->",b,go(a,b),flush=True)
    except Exception as x: print(a,b,repr(x)[:200])
from freesail.world.geo import Position
from freesail.world.ships import land_crossing as L
import random; b=w.scenario
B=None
from freesail.world.business import Business
for q in ((48.9,-2.9),(49.3,-2.9),(49.6,-2.9),(49.9,-2.4),(50.2,-1.2)):
    s=Position(*q); legs=to_first_anchor(_plan_of_legs(pl.legs_for(read_intent(w,"bound for St Malo"),s))); print("from sea",q,"to St Malo:",L(w,s,legs) or "CLEAR"); 
    o=to_first_anchor(_plan_of_legs(pl.legs_for(read_intent(w,"bound for "+str(int(q[0]))+" "+"%.1f"%((q[0]%1)*60)+" N "+str(int(-q[1]))+" "+"%.1f"%((-q[1]%1)*60)+" W"),P["st-malo"].anchorage.position,departing="st-malo"))); print("   out to there:",L(w,P["st-malo"].anchorage.position,o) or "CLEAR")
