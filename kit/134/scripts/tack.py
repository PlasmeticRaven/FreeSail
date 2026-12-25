import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
import farvia as F, freesail.world.captains as C
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.ships import land_crossing
w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=180.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":49.0,"lon_deg":-6.4},region="channel-west",nation="britain"))
p=w.dealings.ports["torbay"]; at=p.anchorage.position
w.world_order(f'ship: a topsail schooner "Fly" of Britain at {C.plain_position(at)}, bound for {p.name}, intent: bound for {p.name} [reason: a test]',"the test"); w.run(120); v=w.sea_vessels.find("Fly")
from freesail.world.brains import berth_figures_of
print("arrived?",C.Planner(w).arrived(p,v.position,berth_figures_of(v)),"departing",v.brain._departing)
w.world_order(f'ship "Fly": intent bound for {p.name} via the Bolt Head [reason: a test]',"the test"); w.sea_vessels.vessels=[v]; dry=beat=0; said=""
for k in range(360):
    w.clock.tick+=60; v.brain.tick(); 
    if k==1: print("line crosses",repr(land_crossing(w,v.position,v.plan)),[q[2] for q in v.plan if len(q)>2])
    v.tick(w,60.0); d=w.chart.depth_at(v.position)
    if d<0: dry+=1; beat+=v.tack!=0
print("dry",dry,"on a beat",beat,"warning",repr(v.warning))
