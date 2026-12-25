import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf=load_scenario("data/scenarios/convoy.yaml"); w=make_scenario_world(sf); begin(w,sf); seen={}
while w.clock.tick<24*3600:
    w.run(600)
    for v in w.sea_vessels.vessels:
        d=w.chart.depth_at(v.position); st=("full" if v.crew is not None else "far", "over land" if d is not None and d<0 else "afloat", v.brain is not None, v.done)
        if seen.get(v.name)!=st: seen[v.name]=st; print(w.clock.tick,v.name,st,flush=True)
p=w.players; print("player",p.captain.state if p.captain else None, w.position, "anchor",p.at_anchor)
