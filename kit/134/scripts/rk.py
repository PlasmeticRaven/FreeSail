import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf=load_scenario("data/scenarios/dispatches-falmouth.yaml"); w=make_scenario_world(sf,seed=int(sys.argv[1])); begin(w,sf); w.run(int(sys.argv[2]))
for e in w.log:
    if "rock" in e.text.lower(): print(e.tick,e.kind,e.text[:260])
