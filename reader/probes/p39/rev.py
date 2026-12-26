"""V38: a set whose leader is NOT gone in: hove to, far out of sight, at an anchor, taken by an enemy; and one who is gone. Three hours each."""
import sys, math; sys.path[:0] = ["tests", "."]
from tests.test_squadrons import convoy_world
from tests.test_crews import put
from freesail import units
from freesail.world import prizes as PZ, squadrons as Q
from freesail.world.geo import bearing_and_distance, destination
for how in sys.argv[1:]:
    w, sq, harpy = convoy_world(); w.run(600); ids = list(sq.others()); lv = Q.Squadron.leave; went = []
    def leave(self, world, vid, why=""): went.append((world.clock.tick, vid, why)); return lv(self, world, vid, why)
    Q.Squadron.leave = leave
    if how == "hove to": harpy.brain = None; harpy.plan = [("lie_to", math.inf)]
    if how == "at anchor": harpy.brain = None; harpy.plan = [("lie_to", math.inf)]; harpy.state = "at anchor"
    if how == "out of sight":
        d = destination(harpy.position, 90.0, 12 * 1852.0); harpy.position = d
    if how == "taken":
        q = destination(harpy.position, 90.0, 0.2 * 1852.0)
        fr = put(w, "frigate", "france", {"lat_deg": q.lat_deg, "lon_deg": q.lon_deg}, "bound for Brest", "bound for Brest", name="Renard")
        harpy.struck = True; PZ.possess(w, fr, harpy, by="a test", said=False)
    if how == "gone": harpy.done = True
    for i in range(3):
        w.run(3600)
        s = w.squadrons.sets
        print(how, f"h{i+1}", "sets", [(q.name, q.commander, len(q.members)) for q in s], "harpy", harpy.nation, harpy.state, harpy.done, "| ships:", [(v.name, v.state, round(bearing_and_distance(harpy.position, v.position)[1]/1852, 1), (v.plan or [("none",)])[-1][0::2]) for v in map(w.vessels.get, ids) if v is not None][:3], flush=True)
    print("   let go:", went[:6]); Q.Squadron.leave = lv
