import sys, glob
sys.path[:0] = [".", "tests"]
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
for f in sorted(glob.glob("data/scenarios/*.yaml")):
    n = f.split("/")[-1][:-5]
    try:
        sf = load_scenario(f); w = make_scenario_world(sf); begin(w, sf); w.run(1)
        print(n, [(s.id, s.commander, len(s.members), "prizes %s" % sorted(s.prizes)) for s in w.squadrons.sets], flush=True)
    except Exception as e: print(n, "ERR", repr(e)[:100], flush=True)
print("done")
