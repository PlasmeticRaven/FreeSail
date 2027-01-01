"""V58: is the launch still served as a boat in sight after she is hoisted in, and for how long; her mast laid in, seen from her ship. From a tree's root; no page."""
import sys; sys.path[:0]=["tests","."]
from datetime import datetime
from freesail.api.session import make_world
from freesail.api import queries
from freesail.core.world import Scenario
w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=3.0,gustiness=0.0,variability=0.0,position={"lat_deg":49.6,"lon_deg":-5.2},region="channel-west",ports=["falmouth"],nation="britain"))
w.run(3); own=w.own
def see(t):
    s=queries.snapshot(w,10); print(t,w.clock.tick,w.own.ship.name,"| own boats",[(b["id"],b["place"]) for b in s.get("boats") or []][:1],"| in sight",[(x["range_m"],{k:v for k,v in (x["snap"].get("spars") and {q["id"]:q.get("state") for q in x["snap"]["spars"]} or {}).items()},x["snap"].get("oars")) for x in s.get("ships") or [] if x["range_m"]<2000 and len(x["snap"].get("spars") or [])<5],"own spars" if w.own is not own else "",[(q["id"],q.get("state")) for q in s["spars"]] if w.own is not own else "")
for o,n in (("go to the launch",60),("out oars",0),("give way",0),("steer south",120)): w.submit(o); w.run(n)
see("in her"); w.follow("the ship"); w.run(61); see("from her ship"); w.follow("the Amazon's launch"); w.run(5); w.submit("come alongside")
for _ in range(400):
    w.run(1)
    if w.own is own: break
see("just hoisted in"); 
for n in (1,20,40): w.run(n); see(f"+{n}")
