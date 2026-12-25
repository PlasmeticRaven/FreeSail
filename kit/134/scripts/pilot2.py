# two ships asking at one port; and the pilot's own boat back for him; on the trunk
from freesail.world.crews import promote
from freesail.world.geo import bearing_and_distance
from tests.test_brains import put, world_at
nm=lambda a,b: round(bearing_and_distance(a,b)[1]/1852,2)
w = world_at(50.02, -5.02); port = w.ports.find("Falmouth")
def client(name, east, north):
    v = put(w, "cutter", "britain", w.position.advanced(east*1852, north*1852), "bound for Falmouth", name=name); return promote(w, v)
a, b = client("Raven", 2, 1), client("Harpy", -2, 1)
for h in (w.own, a, b): h.dealings._launch_cutter(port, "bring")
ids = [h.dealings.cutter_id for h in (w.own, a, b)]
print("three requests, ids", ids, "boats on the sea", [v.id for v in w.vessels.vessels if "pilot" in v.id])
print("one body for all three:", len({id(h.dealings._cutter()) for h in (w.own, a, b)}) == 1)
print("Harpy declines:", b.dealings.answer_pilot("decline the pilot")[0])
print("the player's boat is now", w.own.dealings._cutter().plan[:1], "errand in the player's book", w.own.dealings.cutter_errand)
# keeping company: whose
w2 = world_at(50.02, -5.02); port = w2.ports.find("Falmouth")
v = put(w2, "cutter", "britain", w2.position.advanced(3*1852, 0), "bound for Falmouth", name="Raven"); h = promote(w2, v)
h.dealings._launch_cutter(port, "bring"); c = h.dealings._cutter(); c.position = h.position.advanced(300, 0)
h.dealings.answer_pilot("take the pilot")
print("taken by Raven, three cables off her; keeps company:")
for k in range(4):
    c.tick(w2, 600); print("   to PLAYER", nm(c.position, w2.position), "to RAVEN", nm(c.position, h.position))
