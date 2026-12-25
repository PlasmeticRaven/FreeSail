"""dispatches-falmouth at a seed to a tick: saves the game a little before, then ticks on to the fault."""
import sys, time, traceback
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.core.replay import save_to_file
scen, seed, before, last, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
sf = load_scenario(f"data/scenarios/{scen}.yaml"); w = make_scenario_world(sf, seed=seed); begin(w, sf)
t = time.time()
try:
    while w.clock.tick < last:
        w.tick()
        if w.clock.tick == before:
            print("saved", save_to_file(w, out), round(time.time() - t), "s", flush=True)
        if w.clock.tick % 6000 == 0:
            print(w.clock.tick, round(time.time() - t), flush=True)
    print("no fault to", w.clock.tick)
except Exception as e:
    traceback.print_exc(file=sys.stdout)
    f = w.fault
    print("FAULT", f.tick, f.kept, f.when, f.error, f.lines)
for v in w.vessels.vessels:
    if v.name in ("Hasard", "Prosperous"):
        print(v.name, v.id, v.nation, v.role, v.detail, "brain", v.brain is not None, "goal", v.goal, "|", v.intent_words, "| state", v.state, "struck", v.struck, v.position.to_dict())
