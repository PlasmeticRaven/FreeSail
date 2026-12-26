"""404's third scene (tests/test_far_last_list.py): when is the brig retaken, the cruiser north or south of her? argv: bearing hours"""
import sys
sys.path.insert(0, "tests")
import test_far_last_list as T
from freesail import units
P, destination = T.P, T.destination
def go(brg, held, mins, dist=0.6):
    w = T.world_at(49.5, -5.5); w.crewed_settings = {"cap": 0}; w.submit("heave to"); w.run(60)
    here = destination(w.position, 180.0, 2.0 * units.NAUTICAL_MILE)
    brig = T.put(w, "merchant brig", "britain", T._at(here), "bound for Falmouth", "bound for Falmouth")
    am = T.put(w, "frigate", "britain", T._at(destination(here, brg, dist * units.NAUTICAL_MILE)), "cruising off the Lizard within 20 miles", intent="cruise off the Lizard within 20 miles", name="Amethyst")
    if held: (am.brain.spoken_ids if held == "spoken" else am.brain.given_up).add(brig.id)
    T._taken_by_the_french(w, brig)
    for i in range(mins):
        w.run(60)
        r = P.record_of(brig) or {}
        if r.get("retaken"): return i + 1, w.clock.tick, r.get("recaptor") == am.id
        if i % 10 == 0 and "-v" in sys.argv:
            d = units.NAUTICAL_MILE; from freesail.world.geodesy import distance as dist_ 
            print("  ", w.clock.tick, am.brain.state, brig.brain.state if brig.brain else None, brig.goal, round(dist_(am.position, brig.position)/d, 2), round(getattr(brig,'heading',0)), round(getattr(am,'heading',0)))
    return None, w.clock.tick, am.brain.state
for brg in (0.0, 180.0):
    for held in (None, "spoken", "given up"):
        print(brg, held, go(brg, held, int(sys.argv[1])), flush=True)
