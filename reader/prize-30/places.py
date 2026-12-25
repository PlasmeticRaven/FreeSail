# ruff: noqa
"""Every ship's place each ten minutes on a shipped day, to compare two builds: python places.py <scenario> <hours> <out> [detach]"""
import sys, json
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
n,hours,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
sf=load_scenario(f"data/scenarios/{n}.yaml"); w=make_scenario_world(sf); begin(w,sf); r=[]
if "dissolve" in sys.argv:
    w.run(600)
    for s in list(w.squadrons.sets): print(w.world_order(f'squadron "{s.name}": dissolve',"the reader").text[:200])
while w.clock.tick<hours*3600:
    w.run(600); r.append({v.id:(repr(v.position.lat_deg),repr(v.position.lon_deg),v.state,[str(k[-1])[:20] for k in (v.plan or [])][:4]) for v in w.vessels.vessels})
json.dump([r,[f"{e.tick} {e.text}" for e in w.log]],open(out,"w")); print(n,"awake now",sum(1 for h in w.hulls.values() if getattr(h,"awake",True)),"ships",len(r[-1]))
