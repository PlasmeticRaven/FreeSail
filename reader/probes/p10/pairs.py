import sys; sys.path[:0]=[".","tests","tools"]
import audit_chart as A
from types import SimpleNamespace as NS
from freesail.world.ports import load_port, port_files
from freesail.world.captains import Planner
from freesail.world.brains import _plan_of_legs
from freesail.world.ships import land_crossing
from freesail.world.geo import Position
c=A.load_chart(A.CHART_NAME); w=NS(chart=c,dealings=None); pf=port_files(); pl=Planner(w)
P={k:load_port(pf[k],c) for k in "alderney poole portsmouth st-helier st-malo st-peter-port weymouth".split()}
import inspect; print(inspect.signature(Planner.legs_for))
def go(a,b):
    s=P[a]; out=_plan_of_legs(pl._port_track(s,"to_sea")) or [("to",s.outer_road.position,"road")]; last=[l[1] for l in out if len(l)>1 and isinstance(l[1],Position)][-1]
    try: legs=_plan_of_legs(pl.legs_for(P[b],last)) 
    except TypeError:
        legs=_plan_of_legs(pl.legs_for(last,P[b]))
    own=land_crossing(w,s.anchorage.position,out); rest=land_crossing(w,last,legs); return "own track: %s | after it: %s"%(own or "clear",rest or "clear"),len(legs)
for a in ("st-malo","st-helier"):
    for b in P:
        if a!=b:
            try: print(a,"->",b,go(a,b),flush=True)
            except Exception as x: print(a,b,repr(x)[:200])
for b in P:
    if b!="st-malo":
        try: print(b,"-> st-malo",go(b,"st-malo"),flush=True)
        except Exception as x: print(b,repr(x)[:150])
