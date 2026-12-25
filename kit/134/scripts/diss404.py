import sys
sys.path[:0] = [".", "tests"]
from tests.test_squadrons import convoy_world
w, sq, h = convoy_world(); w.run(180)
if sys.argv[1] == "dissolve": print(w.world_order('squadron "the convoy": dissolve', "me").data.get("result"))
else: h.done = True
w.run(120)
print([(v.name, v.under_orders_of, v.squadron, v.state, v.plan[-1:]) for v in w.vessels.vessels], w.squadrons.sets)
