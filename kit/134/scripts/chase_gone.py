"""A far chaser whose chase goes in to her port and is done with the sea (the trunk)."""
import sys
sys.path[:0]=[".","tests"]
from freesail import units
from freesail.world.geo import bearing_and_distance, destination, Position
from tests.test_brains import put, world_at
w = world_at(49.5, -5.5, intent="keep the station off the Lizard within 10 miles"); w.crewed_settings = {"cap": 0}; w.run(60)
start = Position(50.2217,-3.6417)
a = destination(start, 200.0, 3.0*1852); b = destination(start, 200.0, 5.5*1852)
prey = put(w, "merchant brig", "france", {"lat_deg":a.lat_deg,"lon_deg":a.lon_deg}, "bound for the Start", intent="bound for the Start", name="Prey")
hunter = put(w, "brig-sloop", "britain", {"lat_deg":b.lat_deg,"lon_deg":b.lon_deg}, "bound for the Start", intent="cruise off the Start", name="Hunter")
last=None
for i in range(1500):
    w.run(10)
    s=(prey in w.vessels.vessels, hunter in w.vessels.vessels, hunter.brain.state, [l[0] if l[0]!='to' else l[2] for l in hunter.plan], prey.state)
    if s!=last: print(w.clock.tick, s, round(bearing_and_distance(prey.position,hunter.position)[1]/1852,2), round(bearing_and_distance(start,hunter.position)[1]/1852,2), flush=True); last=s
    if not s[1]: print("HUNTER GONE", hunter.story[-4:] if hunter.story else "", hunter.brain.history[-4:]); break
