"""Fault 374 at the roads the chart already marks: which of them have water beyond a cable within a mile and a half (LIST), and a captain who comes there by night with the wind out of the port (PORT HULL HOURS). Run in a tree."""
import sys, os, math, glob, collections
sys.path.insert(0, os.getcwd()); sys.path.insert(0, "tests")
from datetime import datetime
from test_captains import SCHOONER, Scenario, make_world, Position
from freesail import units
from freesail.world.geo import bearing_and_distance as bd, destination
import yaml
NM = 1852.0
FEAT = {}
for f in glob.glob("data/charts/features/*.yaml"):
    if f.endswith("index.yaml"): continue
    for m in __import__("re").finditer(r"^\s*- id: (\S+)", open(f).read(), 8): FEAT.setdefault(m.group(1), os.path.basename(f)[:-5])
def region(pid):
    d = yaml.safe_load(open(f"data/ports/{pid}.yaml"))
    for k in ("outer_road", "anchorage", "mooring"):
        fid = (d.get(k) or {}).get("feature")
        if fid in FEAT: return FEAT[fid]
    return None
def world(pid, pos, hour=20, wind=270.0, hull=SCHOONER, head=0.0):
    return make_world(7, hull, Scenario(start_time=datetime(1805, 6, 12, hour, 0), wind_from_deg=wind, wind_speed_kn=12.0, gustiness=0.0, variability=0.0, position=pos.to_dict(), region=region(pid), ports=[pid], ship_heading_deg=head))
if sys.argv[1] == "LIST":
    for f in sorted(glob.glob("data/ports/*.yaml")):
        pid = os.path.basename(f)[:-5]
        d = yaml.safe_load(open(f))
        if not d.get("outer_road"): continue
        try:
            w = world(pid, Position(45.0, -8.0)); p = w.dealings.ports[pid]
        except Exception as x: print(pid, "?", repr(x)[:90]); continue
        deep = [w.chart.depth_at(destination(p.outer_road.position, b, r * NM)) or 0.0 for r in (0.5, 1.0, 1.5) for b in range(0, 360, 15)]
        n = sum(x > 40 * units.FATHOM for x in deep); m = sum(x > 80 * units.FATHOM for x in deep)
        if n: print(pid, region(pid), "road", p.outer_road.name, "at it", round((w.chart.depth_at(p.outer_road.position) or 0) / units.FATHOM), "fathoms; of 72 places within 1.5 miles over 40 fathoms:", n, "over 80:", m, "tide", (p.tide or {}).get("enter_on"), "road to anchorage", round(bd(p.outer_road.position, p.anchorage.position)[1] / NM, 1), flush=True)
    sys.exit()
pid, hull, hours = sys.argv[1], sys.argv[2], float(sys.argv[3])
w = world(pid, Position(45.0, -8.0)); p = w.dealings.ports[pid]; road, berth = p.outer_road.position, p.anchorage.position
inward = bd(road, berth)[0] % 360 if bd(road, berth)[1] > 200 else None
# from four miles off, on the bearing where the whole line to the road has water; the wind out of the port (foul to go in)
def clear(b): return all((w.chart.depth_at(destination(road, b, r * NM)) or 0) > 25 for r in (0.5, 1, 1.5, 2, 3, 4))
bs = [b for b in range(0, 360, 15) if clear(b)]
if not bs: print(pid, "no clear water for four miles"); sys.exit()
fair = len(sys.argv) > 4 and sys.argv[4] == "fair"
wind = float(sys.argv[4]) if len(sys.argv) > 4 and not fair else (inward if inward is not None else (bs[0] + 180) % 360)
b = min(bs, key=lambda x: abs(abs((x - wind + 180) % 360 - 180) - 90))  # a beam wind to the road
if fair: b = max(bs, key=lambda x: sum((x + k) % 360 in bs for k in range(-60, 75, 15))); wind = (b + 30.0) % 360  # from the middle of the open water, the wind on her quarter
w = world(pid, destination(road, b, 4 * NM), wind=wind, hull=SCHOONER if hull == "schooner" else hull, head=(b + 180) % 360)
w.submit("set plain sail"); w.run(60); w.captain.set_intent(f"bound for {p.name}")
st = collections.Counter(); false = 0; held = None
for i in range(int(hours * 60)):
    w.run(60); s = w.captain.state; st[s] += 1
    if s in ("at anchor", "in port") and not w.at_anchor: false += 1
    if w.at_anchor and held is None: held = (i, round(bd(w.position, road)[1] / NM, 2))
    if w.ship.extra.get("aground"): break
o = [e for e in w.log if e.kind.startswith("order.") and str((e.data or {}).get("order", "")) == "come to an anchor"]
h = [e for e in w.log if e.kind == "order.accepted" and str((e.data or {}).get("order", "")) == "heave to" and "ground" in e.text]
why = [e.text for e in o if "serve" in e.text][:1]
print(pid, hull, "wind", round(wind), "from", b, "| orders to anchor", len(o), "refused", sum(e.kind == "order.rejected" for e in o), "| lay to for want of ground", len(h), "| minutes falsely at anchor", false, "| held at minute, miles from the road", held, "| end", w.captain.state, bool(w.at_anchor), round(bd(w.position, road)[1] / NM, 2), "aground", bool(w.ship.extra.get("aground")), "|", why, flush=True)
