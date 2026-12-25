"""The player's own ship a member of the convoy: the commodore done with the sea."""
import sys
sys.path[:0] = [".", "tests"]
from tests.test_squadrons import convoy_world
from freesail.world.geo import destination
w, sq, h = convoy_world()
h.position = destination(w.position, 60.0, 2000.0)
sq.join(w, "the ship")
w.run(240)
if sys.argv[1] == "hand": w.submit("steer south by west")
w.run(60)
n = len(w.log)
print(sq.members, w.captain.state, w.captain.held, bool(w.ship.extra.get("station")))
if sys.argv[2:] == ["asked"]: raise SystemExit
h.done = True
w.run(240)
print([s.id for s in w.squadrons.sets], w.captain.state, w.captain.held, bool(w.ship.extra.get("station")), [l.words for l in w.captain.legs], repr(w.vessels.get("the ship").under_orders_of), repr(w.vessels.get("the ship").squadron))
for e in w.log[n:]: print("  ", e.kind, "|", e.text[:220])
