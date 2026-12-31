# ruff: noqa
"""The owner's case: a consort under our orders, her own captain in command, a mile and a half off by night: her lantern by whose order, our signal to tack, and what she does; then a scripted captain of hers standing by for `a signal seen`, and our own officer. python consort.py [cap] (cwd a tree)"""
import sys
from night import *
from night import _sea_at
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import captain as captain_station
from freesail.agents.model import Reply
def go(lantern_ours,cap=2):
    w=_sea_at(49.5,-5.5,"data/ships/frigate-36.yaml",datetime(1805,6,12,23,0),climatology=True,sky={"weather":"clear","visibility":"the horizon"},crewed={"cap":cap,"range_nm":8})
    o=destination(w.position,45.0,1.3*1852); v=put(w,"brig-sloop","britain",{"lat_deg":o.lat_deg,"lon_deg":o.lon_deg},"bound for Falmouth",intent="bound for Falmouth",name="Harpy"); w.run(60)
    print(w.world_order('ship "Harpy": under the orders of the ship').text[-120:]); w.submit("set plain sail"); w.submit("steer north-east")
    if lantern_ours: w.submit("hoist the stern lantern")
    w.run(240); return w,v
for lit in (True,False):
    print("== our lantern lit:",lit); w,v=go(lit); c=v.crew; lk=S.vessel_locker(v); print("   her lights:",lk.lights,"| at",round(bd(w.position,v.position)[1]/1852,2),"nm; she sees",[s.seen_as for s in c.lookout.sightings if s.seen_as in("sail","light")]); n=len(c.log); m=len(w.log); h0=v.heading_deg
    w.submit("make the signal to tack"); w.run(1200); print("   hers:",*[(e.tick,e.kind,e.text[:120]) for e in list(c.log)[n:] if "signal" in e.kind or "tack" in e.text.lower()][:7],sep="\n      "); print("   ours:",*lines(w.log,m)[-4:],sep="\n      "); print("   her head",round(h0),"->",round(v.heading_deg))
print("== a scripted captain of hers, standing by for a signal seen"); w,v=go(True); c=v.crew; got=[]
def act(last,turns): got.append((w.clock.tick,str(last)[:0]+str((last.get("reason") if isinstance(last,dict) else "")) )); return Reply(calls=[call("stand_by",until="a signal seen")])
h=Harness(c,captain_station(SamplingPolicy.in_lockstep(14400,"urgent"),14400,world=c),Fake([act],loop=True)); h.start(); w.run(120); print("   standing by:",h.agent.stand_by and h.agent.stand_by.words); t=w.clock.tick; w.submit("make the signal to tack"); w.run(600); print("   signal ordered at",t,"| woken at",got)
