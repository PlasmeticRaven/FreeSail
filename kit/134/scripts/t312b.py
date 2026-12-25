import sys,os,time; sys.path[:0]=[os.getcwd()]
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import captains as C
from freesail.world.geo import Position, bearing_and_distance as bd
t0=time.time()
sea={"brest":Position(48.25,-5.0),"falmouth":Position(50.0,-5.0)}
def lying(pid,hour=16):
    road={"brest":(48.345,-4.70),"falmouth":(50.140,-5.028)}[pid]
    w=make_world(7,"data/ships/merchant-brig.yaml",Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=270.0,wind_speed_kn=10.0,gustiness=0.0,variability=0.0,position={"lat_deg":road[0],"lon_deg":road[1]},region="channel-west",ports=["falmouth","brest"],nation="denmark",ship_heading_deg=200.0,ship_speed_kn=2.0))
    w.submit("let go the best bower"); w.run(300); assert w.at_anchor
    return w
for pid,name in (("brest","Brest"),("falmouth","Falmouth")):
  for hour in (16,):
    w=lying(pid,hour); cap=w.captain; print(pid,w.at_anchor,cap.state,time.time()-t0)
    port=w.ports.ports[pid]
    print(cap.set_intent(f"bound for {name}"), cap.commands)
    cap.legs=C.Planner(w).legs_for(cap.intent,sea[pid],"",cap._berth_figures()); cap.leg_i=[l.kind for l in cap.legs].index("road")
    p=C.Perception.read(w); print("tide",p.high_waters,p.now,cap._tide_serves(port,p,"enter"),p.tide_is("flood"),p.tide_left_h("flood"),p.tide_left_h("ebb"),p.daylight,p.visibility,p.in_port,p.manoeuvre)
    cap.state="on passage"; cap._leg_reached(cap.legs[cap.leg_i],p)
    print(cap.state,cap._waits,cap.leg_i)
    w.run(600); print(cap.state,cap.intent.done,cap._waits,w.at_anchor,time.time()-t0)
    for e in w.log[-14:]: print("  ",e.tick,e.kind,e.text[:150])
