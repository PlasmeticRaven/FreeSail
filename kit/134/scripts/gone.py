from freesail.world.crews import promote, demote
from tests.test_brains import put, world_at
w = world_at(49.5, -5.5); port = w.ports.find("Falmouth")
v = put(w, "cutter", "britain", port.outer_road.position.advanced(9000, 0), "bound for Falmouth", name="Raven"); h = promote(w, v)
h.dealings._launch_cutter(port, "bring"); c = h.dealings._cutter()
print("client", c.pilot_client, "in hulls", h.id in w.hulls)
demote(w, v)
print("after she sleeps: in hulls", h.id in w.hulls, "boat target", c._ship_target(w) is not None)
for k in range(3): c.tick(w, 60)
print("boat plan", c.plan, "done (off the sea)", c.done, "from the road m", round(__import__('freesail.world.geo',fromlist=['x']).bearing_and_distance(c.position, port.outer_road.position)[1]))
