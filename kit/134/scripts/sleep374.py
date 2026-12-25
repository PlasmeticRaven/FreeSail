import sys, os, time, collections; sys.path[:0]=[".","tests"]
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import crews as K
from freesail.world.captains import Perception
from freesail.world.geo import bearing_and_distance
from tests.test_brains import put
import freesail.evolutions.scripts as EV
if os.environ.get("OLD374"): EV.no_anchoring_here=lambda ship: None
w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,21,30),wind_from_deg=270.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,
  position={"lat_deg":35.96,"lon_deg":-5.66},region="strait",ports=["tarifa"],nation="britain"))
w.submit("set plain sail"); w.submit("heave to")
v=put(w,"topsail schooner","britain","35 59.1 N 5 40.8 W","bound for Tarifa","bound for Tarifa",name="Trader")
for i in range(150):
    w.run(60)
    h=v.crew
    if h is None or h.shape!="full": 
        if i%10==0: print(w.clock.tick,"not awake",v.plan[:2])
        continue
    m=str(h.readings.value("manoeuvre_in_hand"))
    if i%15==0: print(w.clock.tick,h.captain.state,m,h.at_anchor,EV.cannot_anchor(h.ship,None,None) and "", round(bearing_and_distance(w.position,h.position)[1]/1852,1))
    if m=="hove to" or h.captain.state=="at anchor": break
print("STOPPED",w.clock.tick,h.captain.state,m,h.at_anchor)
at=h.position
K.demote(w,v)
print("ASLEEP state",v.brain.state,"plan",v.plan[:3],"sail",v.sail_state, h._far_anchored)
for i in range(6):
    w.run(1800); print(w.clock.tick,v.detail,v.brain.state,v.plan[:2],round(bearing_and_distance(at,v.position)[1]/1852,2),"miles from where she slept", h.shape)
