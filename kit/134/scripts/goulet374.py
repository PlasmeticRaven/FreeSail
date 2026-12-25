"""Fault 374, a road beyond the port's reach: a schooner in the Goulet of Brest by day on the flood, and the wind flies into the east when she is more than two miles from the road and from the bay. goulet374.py HULL HOURS"""
import sys, os, collections, math
sys.path.insert(0, os.getcwd()); sys.path.insert(0, "tests")
from datetime import datetime
from test_captains import SCHOONER, Scenario, make_world, Position
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
hull, hours, hour = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
w = make_world(7, SCHOONER if hull == "schooner" else hull, Scenario(start_time=datetime(1805, 6, 12, hour, 0), wind_from_deg=270.0, wind_speed_kn=12.0, gustiness=0.0, variability=0.0,
    position=Position(48.336, -4.68).to_dict(), region="channel-west", ports=["brest"], ship_heading_deg=90.0))
port = w.dealings.ports["brest"]; w.submit("set plain sail"); w.run(60); w.captain.set_intent("bound for Brest"); turned = None; st = collections.Counter()
for i in range(int(hours * 60)):
    w.run(60); a, b = (bd(w.position, q.position)[1] / 1852 for q in (port.outer_road, port.anchorage))
    st[(w.captain.state, bool(w.at_anchor))] += 1
    if turned is None and a > 2.4 and b > 2.4: turned = w.clock.tick; w.wind.follow(math.radians(80.0), units.knots_to_ms(12.0)); print("wind E at", w.clock.ship_time.strftime("%H:%M"), round(a, 2), round(b, 2))
    if i % 30 == 29: print(w.clock.ship_time.strftime("%H:%M"), w.captain.state, bool(w.at_anchor), round(a, 2), round(b, 2), w.readings.value("manoeuvre_in_hand"), flush=True)
print(dict(st), "aground", bool(w.ship.extra.get("aground")))
for e in w.log:
    if e.kind in ("captain.state", "ship.anchored", "ship.aground", "ship.under_way") or ("anchor" in e.text and e.kind.startswith("order")) or "serve" in e.text: print("  ", e.tick, e.kind, e.text[:200])
