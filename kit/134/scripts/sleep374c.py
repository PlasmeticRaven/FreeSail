"""374: a trader with a captain of her own lies to off La Palma, looking for ground; the player's frigate is near. She is put to sleep as she lies to: does she go on to her port, and is she never "at anchor" where nothing holds her?"""
import sys, os; sys.path[:0] = [".", "tests"]
from datetime import datetime
from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import crews as K
from freesail.world.geo import Position, bearing_and_distance, destination
from tests.test_brains import put
road = Position(28.6820, -17.7610); at = destination(road, 120.0, 1.5 * units.NAUTICAL_MILE); me = destination(road, 100.0, 2.6 * units.NAUTICAL_MILE)
def dm(v, a, b): h = a if v >= 0 else b; v = abs(v); return f"{int(v)} {(v % 1) * 60:.2f} {h}"
w = make_world(7, "data/ships/frigate-36.yaml", Scenario(start_time=datetime(1805, 6, 12, 9, 40), wind_from_deg=45.0, wind_speed_kn=12.0, gustiness=0.0, variability=0.0, position={"lat_deg": me.lat_deg, "lon_deg": me.lon_deg}, region="canaries", ports=["santa-cruz-de-la-palma"], nation="britain"))
w.submit("set plain sail"); w.submit("heave to")
v = put(w, "topsail schooner", "britain", dm(at.lat_deg, "N", "S") + " " + dm(at.lon_deg, "E", "W"), "bound for Santa Cruz de la Palma", "bound for Santa Cruz de la Palma", name="Trader")
stop = sys.argv[1] if len(sys.argv) > 1 else "hove to"
while w.clock.tick < 14400:
    w.run(20); h = v.crew
    if h is None or h.shape != "full": continue
    m = str(h.readings.value("manoeuvre_in_hand"))
    if h.captain._business.get("lies_to_till") and m == stop: break
    if h.at_anchor: break
print("STOPPED", w.clock.tick, "state", h.captain.state, "| doing", m, "| anchored", bool(h.at_anchor), "| glass till", h.captain._business.get("lies_to_till"), "| miles from the road", round(bearing_and_distance(h.position, road)[1] / 1852, 2), flush=True)
K.demote(w, v); K.CREWED_NM = 0.0
print("ASLEEP state", v.brain.state, "plan", v.plan[:2], flush=True)
for i in range(16):
    w.run(300); print(w.clock.tick, "|", v.detail, "|", v.brain.state, v.plan[:1], "| miles from the road", round(bearing_and_distance(v.position, road)[1] / 1852, 2), "| shape", getattr(v.crew, "shape", None), "| in the world", v in w.traffic.vessels if hasattr(w, "traffic") and hasattr(w.traffic, "vessels") else "?", flush=True)
