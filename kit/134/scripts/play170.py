import sys
from datetime import datetime
from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import Position, bearing_and_distance
from freesail.world.ships import land_crossing
import freesail.world.captains as C
def world(lat=49.8, lon=-5.3, intent=None, ship="data/ships/brig.yaml", **kw):
    sc=Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":lat,"lon_deg":lon},region="channel-west",**kw)
    return make_world(7,ship,sc)
mode=sys.argv[1]
if mode=="made":      # a far ship put on the sea with that intent
    w=world(49.4,-5.9); e=w.world_order('ship: a merchant brig "Hope" of Britain at 49 48 N 5 18 W, bound for Dartmouth, intent: bound for Dartmouth [reason: a test]',"the test"); print(e.kind,e.data.get("result"),e.text)
elif mode=="told":    # a far ship already at sea, given it
    w=world(49.0,-6.4)
    from tests.test_brains import put
    v=put(w,"merchant brig","britain","49 48 N 5 18 W","bound for 49 30 N 4 30 W","bound for 49 30 N 4 30 W",name="Hope"); w.run(120)
    e=w.world_order('ship "Hope": intent bound for Dartmouth [reason: a test]',"the test"); print(e.data.get("result"),e.text[:260]); print("intent kept:", v.brain.intent.words, "plan kept:", [str(q[2]) if len(q)>2 else q[0] for q in v.plan]); 
    for h in range(26):
        w.run(3600); d=w.chart.depth_at(v.position); cd=w.chart.coast_distance(v.position)
        print(h+1,"h",C.plain_position(v.position),"depth",None if d is None else round(d,1),"plan",[str(q[2]) if len(q)>2 else q[0] for q in v.plan][:2],v.brain.state,"warning",repr(v.warning)[:80],"done",v.done)
        if v.done: break
elif mode=="ordered": # the player's order
    w=world(); w.submit("set plain sail")
    for t in ("shape a course for Dartmouth",): e=w.submit(t); print(e.kind,"|",e.text)
elif mode=="far":     # a station on a far ship
    from tests.test_crews import _held_far_cutter, hove_to_world
    w=hove_to_world(); v,crew=_held_far_cutter(w,"49 48 N 5 18 W"); e=crew.submit("shape a course for Dartmouth",actor="the captain"); print(e.kind,"|",e.text)
if mode=="far2":
    from freesail.world import crews as K
    from tests.test_brains import put
    w=world(49.0,-6.4); v=put(w,"cutter","britain","49 48 N 5 18 W","bound for Falmouth",name="Raven"); w.world_order('ship "Raven": intent wait here for orders'); vessel,crew=K.station_world(w,"Raven"); crew.captain.seated=True
    e=crew.submit("shape a course for Dartmouth",actor="the captain"); print(e.kind,"|",e.text)
    e=crew.submit("shape a course for Dartmouth via Start Point",actor="the captain"); print(e.kind,"|",e.text)
if mode=="near":
    w=world(50.12,-4.10,ship="data/ships/brig.yaml"); e=w.world_order('captain: intent bound for Dartmouth [reason: a test]',"the test"); print(e.data.get("result"),e.text[:160]); n=0
    for k in range(int(sys.argv[2]) if len(sys.argv)>2 else 48):
        w.run(600)
        for x in w.log[n:]:
            if x.kind.startswith(("captain.plan","ship.aground","lookout.land_ahead","captain.state","helm.set")) or "danger" in x.kind or "land" in x.text.lower()[:40]: print("  ",x.tick,x.kind,x.text[:170])
        n=len(w.log)
        if k%3==2: print((k+1)*10,"min",C.plain_position(w.position),"depth",round(w.chart.depth_at(w.position),1),"leg",w.captain.leg_i,"of",len(w.captain.legs))
        if any(x.kind=="ship.aground" for x in w.log): break

if mode=="nearlog":
    w=world(50.12,-4.10,ship="data/ships/brig.yaml"); w.world_order('captain: intent bound for Dartmouth [reason: a test]',"the test"); w.run(16200)
    for x in w.log:
        if x.kind.startswith(("order","evolution.started","sail","standing","ship.hove","ship.filled","captain","helm")): print(x.tick,x.kind,x.text[:170])
