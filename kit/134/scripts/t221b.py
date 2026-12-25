import sys,time; sys.path.insert(0,'.')
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.core import replay as R
from pathlib import Path
t=time.time(); p=lambda s: print(s,round(time.time()-t,1))
sf=load_scenario("data/scenarios/prize-home.yaml"); sf.scenario.position={"lat_deg":49.98,"lon_deg":-4.965}; sf.scenario.ships[0]["position"]={"lat_deg":49.976,"lon_deg":-4.961}; sf.scenario.business="off"; p("load")
w=make_scenario_world(sf); p("make"); begin(w,sf); w.run(60); p("60"); w.run(60); p("120"); w.run(1); p("121"); print(next(x for x in w.hulls.values() if x.ship.name=="Deux Frères").captain.state)
R.write_checkpoint(w,Path("/scratch/x.checkpoint")); p("written"); R.read_checkpoint(Path("/scratch/x.checkpoint")); p("read")
