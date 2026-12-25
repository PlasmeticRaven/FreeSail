import sys,os,time; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
import yaml, standoff_far as F, freesail.world.captains as C, freesail.world.brains as B
from freesail.world.ships import vessel_from_spec, land_crossing
from freesail.world.geo import bearing_and_distance
R=yaml.safe_load(open("data/charts/manifest.yaml")); R=R.get("regions") or R
w=F.world("channel-west",R["channel-west"]["bounds"],270.0,14.0); P={p.name:p for p in w.dealings.ports.values()}
for pair in sys.argv[1:]:
    a,z=pair.split(":"); at=P[a].outer_road.position; w.vessels.vessels=[]
    v=vessel_from_spec(w,{"description":"merchant brig","name":"Hope","nation":"britain","position":at,"goal":"bound for "+C.plain_position(at),"intent":"bound for "+C.plain_position(at)},1); w.vessels.add(v)
    v.brain.set_intent(f"bound for {z}"); v.brain._plan(); x=v.position
    print(pair)
    for q in v.plan:
        if q[0]=="to": print("   %5.1f nm"%(bearing_and_distance(x,q[1])[1]/1852),q[2],C.plain_position(q[1]),q[3:] ); x=q[1]
