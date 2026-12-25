from freesail.world.crews import promote
from freesail.world.geo import bearing_and_distance
from tests.test_brains import put, world_at
nm=lambda a,b: round(bearing_and_distance(a,b)[1]/1852,2)
import sys
w = world_at(49.5, -5.5); w.submit("heave to")
m = put(w, "merchant brig", "britain", w.position.advanced(200, 0), "in company with the ship", name="Hope")
v = put(w, "cutter", "britain", w.position.advanced(3*1852, 0), "bound for Falmouth", name="Raven"); h = promote(w, v)
ship = w.own; print("her plan", m.plan)
w.run(600); print("following the player's ship: Hope is", nm(m.position, ship.position), "from her")
if sys.argv[1] == "follow": w.follow(h.id)
for _ in range(4):
    w.run(1200); print("  viewed:", w.followed, " Hope from the player's ship", nm(m.position, ship.position), " from Raven", nm(m.position, h.position), m.detail)
