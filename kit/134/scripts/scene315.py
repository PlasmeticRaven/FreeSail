"""The short scene: a French cruiser with no port open to him takes a British brig with no brain, far from the player."""
import sys, traceback
from freesail import units
from freesail.world.geo import destination
from freesail.world import prizes as P
from datetime import datetime
from freesail.core.world import Scenario
from tests.test_brains import FRIGATE, make_world, put
def scene(ports, brain=False, seed=7):
    w = make_world(seed, FRIGATE, Scenario(start_time=datetime(1805,6,12,10,0), wind_from_deg=270.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0,
        position={"lat_deg":49.5,"lon_deg":-5.5}, region="channel-west", ports=ports, nation="britain"))
    w.crewed_settings = {"cap": 0}
    w.run(60)
    far = destination(w.position, 180.0, 12.0*units.NAUTICAL_MILE)
    prey = put(w, "merchant brig", "britain", {"lat_deg":far.lat_deg,"lon_deg":far.lon_deg}, "bound for the Start", name="Prosperous", intent="bound for the Start" if brain else "")
    prey.sailing_factor = 0.85
    p = destination(far, 270.0, 1.2*units.NAUTICAL_MILE)
    pv = put(w, "schooner", "france", {"lat_deg":p.lat_deg,"lon_deg":p.lon_deg}, "cruising off the Lizard within 20 miles", intent="cruise for prizes off the Lizard within 20 miles", name="Hasard")
    pv.sailing_factor = 1.0
    return w, prey, pv
if __name__ == "__main__":
    for ports, brain in ((["falmouth","plymouth","brest"], False), (["falmouth","plymouth"], True), (["falmouth","plymouth"], False), ([], False)):
        w, prey, pv = scene(ports, brain)
        try:
            for _ in range(200):
                w.run(60)
                if P.is_prize(prey): break
            print(ports, "brain", brain, "prize", P.is_prize(prey), "tick", w.clock.tick, prey.intent_words, prey.brain and prey.brain.intent, prey.plan)
            a = prey.position
            w.run(7200)
            print("   two hours on:", prey.plan, prey.state, prey.speed_kn, prey.nation, "sailed", P._bearing_distance(a, prey.position)[1]/1852, "from him", P._bearing_distance(pv.position, prey.position)[1]/1852, "retaken", (P.record_of(prey) or {}).get("retaken"))
        except Exception as e:
            f = w.fault
            print(ports, "brain", brain, "RAISED", repr(e)); print("   ", f and (f.tick, f.kept, f.when, f.error, f.lines))
            print("   half done:", prey.nation, prey.role, prey.brain, P.record_of(prey))
