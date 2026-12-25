"""Fault 374, second form: PORT LAT LON HULL HOURS WIND HEAD REGION HOUR: what the captain orders, minute by minute, off a road by night."""
import sys, os
sys.path.insert(0, os.getcwd()); sys.path.insert(0, "tests")
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import bearing_and_distance as bd
from freesail.evolutions import scripts
if not hasattr(scripts, "no_anchoring_here"):  # the old captain's tree
    from freesail.ship.parts import ground_tackle
    scripts.no_anchoring_here = lambda ship: scripts.cannot_anchor(ship, ground_tackle(ship).by_words(None), scripts._water_depth(ship))
port, lat, lon, hull, hours, wind, head, region = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7]), sys.argv[8]
w = make_world(7, f"data/ships/{hull}.yaml", Scenario(start_time=datetime(1805, 6, 12, int(sys.argv[9]), 0), wind_from_deg=wind, wind_speed_kn=12.0, gustiness=0.0, variability=0.0, position={"lat_deg": lat, "lon_deg": lon}, region=region, ports=[port], ship_heading_deg=head, nation="britain"))
road = w.dealings.ports[port].outer_road.position
w.submit("set plain sail"); w.run(60); w.captain.set_intent(f"bound for {w.dealings.ports[port].name}")
last = None; n0 = 0
for i in range(int(hours * 60)):
    w.run(60)
    no = scripts.no_anchoring_here(w.ship)
    now = (w.captain.state, str(w.readings.value("manoeuvre_in_hand")), bool(w.at_anchor), "deep" if no else "ground")
    new = [e.text[:170] for e in w.log[n0:] if e.kind.startswith("order.") and "captain" in str(e.actor)]
    n0 = len(w.log)
    if now != last or new:
        print(i, now, round(bd(w.position, road)[1] / 1852, 2), new, flush=True); last = now
    if w.ship.extra.get("aground"): print("AGROUND"); break
print("end", round(bd(w.position, road)[1] / 1852, 2))
