# fault 170: the twelve starts and seven ports on the trunk's chart; every refused plan taken apart
import sys, json
sys.path.insert(0,"/scratch")
from hl import *
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.brains import _plan_of_legs
PORTS=["falmouth","plymouth","brest","roscoff","morlaix","dartmouth","st-marys"]
STARTS=[(49.8,-5.3),(49.3,-5.0),(49.3,-4.0),(49.6,-3.6),(48.9,-5.6),(48.0,-5.6),(48.6,-6.0),(50.0,-4.6),(49.9,-6.0),(50.4,-5.6),(48.9,-4.4),(48.15,-4.9)]
w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":49.8,"lon_deg":-5.3},region="channel-west"))
print("ports", sorted(w.dealings.ports)[:12], len(w.dealings.ports)); pl=C.Planner(w); ch=w.chart
bad=[]
calls=[]; orig=C.Planner._round_headland
def rec(self,a,b,*k,**kw):
    m=orig(self,a,b,*k,**kw); t=trace(self,a,b); calls.append((a,b,[(x[0],x[2]) for x in t[0]],t[1],t[2])); return m
C.Planner._round_headland=rec
for p in PORTS:
    port=w.dealings.ports.get(p) or w.dealings.ports.get(p.replace("-",""))
    if port is None: print("no port",p); continue
    for s in STARTS:
        calls.clear(); st=Position(*s); legs=pl.legs_for(C.read_intent(w,f"bound for {port.name}"),st,"")
        plan=_plan_of_legs(legs); x=land_crossing(w,st,plan)
        if not x: continue
        name=x.split("leg to ")[1]; a=st; k=0
        for leg in plan:
            if len(leg)<2 or not isinstance(leg[1],Position): continue
            if str(leg[2])==name: break
            a=leg[1]; k+=1
        b=leg[1]; hit=ch.line_shore(a,b,units.CABLE,skip_start_m=units.CABLE,skip_end_m=units.CABLE)
        near=ch.nearby(hit[1],6*NM,("headland","island","rock","ledge"))
        nn=min(near,key=lambda f:bearing_and_distance(hit[1],f.position)[1]).name if near else "none"
        ts=[l.words for l in pl._port_track(port,"from_sea")]
        print(f"{p:10} {s[0]:5} {s[1]:5} leg {k} of {len(plan)} from {C.plain_position(a)} to {name} ({bearing_and_distance(a,b)[1]/NM:.0f} nm) meets land at {C.plain_position(hit[1])} near {nn} | track {ts[:2]} | searches {[(c[2],c[3]) for c in calls]} | plan {[str(q[2]) for q in plan if len(q)>2]}")
