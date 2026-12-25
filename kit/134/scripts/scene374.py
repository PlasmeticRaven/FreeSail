"""Fault 374: a captain bound in by night for a port whose outer road is too deep for his cable. scene374.py PORT HULL WIND HOURS"""
import sys, os, collections
sys.path.insert(0, os.getcwd()); sys.path.insert(0, "tests")
from datetime import datetime
from freesail.world.scenarios import *
from test_captains import SCHOONER, Scenario, make_world, Position
from freesail.world.geo import bearing_and_distance
port, hull, wind, hours = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
import freesail.world.captains as K
if os.environ.get('OLD374'):
    import freesail.evolutions.scripts as EV; EV.no_anchoring_here = lambda ship: None
at = {"tarifa": Position(35.985, -5.68), "gibraltar": Position(36.05, -5.40), "brest": Position(48.315, -4.745)}[port]
sc = Scenario(start_time=datetime(1805, 6, 12, 21, 30), wind_from_deg=wind, wind_speed_kn=12.0, gustiness=0.0, variability=0.0,
              position=at.to_dict(), region="channel-west" if port == "brest" else "strait", ports=[port], ship_heading_deg=90.0 if port == "tarifa" else 30.0)
w = make_world(7, SCHOONER if hull == "schooner" else hull, sc)
w.submit("set plain sail"); w.run(60)
w.captain.set_intent(f"bound for {port.capitalize()}")
road = w.dealings.ports[port].outer_road.position; st = collections.Counter(); far = 0.0
for i in range(int(hours * 60)):
    w.run(60); st[(w.captain.state, w.at_anchor)] += 1
    d = bearing_and_distance(w.position, road)[1] / 1852
    if i % 30 == 29: print(w.clock.ship_time.strftime("%H:%M"), w.captain.state, "at anchor" if w.at_anchor else "", round(d, 2), "miles from the road", "manoeuvre", K.Perception.read(w).manoeuvre, flush=True)
o = [e for e in w.log if "come to an anchor" in str((e.data or {}).get("order", "")) or e.text.startswith("By the captain") and "come to an anchor" in e.text]
print("orders to anchor:", len(o), "refused", sum(e.kind == "order.rejected" for e in w.log if "anchor" in e.text), "states", dict(st), "aground", bool(w.ship.extra.get("aground")))
for e in o[:3] + o[-2:]: print("  ", e.tick, e.kind, e.text[:230])
for e in [e for e in w.log if e.kind in ("captain.state",)][:8]: print("  .", e.tick, e.text[:120])
if os.environ.get("ALL"):
    for e in w.log:
        if float(os.environ["ALL"].split("-")[0]) <= e.tick <= float(os.environ["ALL"].split("-")[1]) and not e.kind.startswith(("standing.held", "clock")): print("   >", e.tick, e.kind, e.text[:170])
