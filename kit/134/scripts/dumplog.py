"""Every hull's log of a day: dumplog.py OUT SCEN HOURS (cwd=tree)"""
import sys,os,gzip,json; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf=load_scenario(f"data/scenarios/{sys.argv[2]}.yaml"); w=make_scenario_world(sf); begin(w,sf); w.run(int(float(sys.argv[3])*3600))
me=w.players if w.players is not None else w.own
json.dump({"me":me.ship.name,"player":[[e.tick,e.kind,e.text] for e in w.log],"hulls":{h.ship.name:[[e.tick,e.kind,e.text] for e in h.log] for h in w.hulls.values()}},gzip.open(sys.argv[1],"wt"))
