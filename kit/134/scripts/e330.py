"""The reach's day (fault 330): a shipped scenario sailed with no orders on the tree it is started in.
e330.py OUT.json SCENARIO HOURS. Every hull at full detail: where and when she takes the ground, and every danger
over whose OWN ground (its extent_m; a cable where it has none) the line of her keel passes, at any water: the
least distance from the mark, the water over the head then, her draught, and whether she struck. The log's digest each hour."""
import sys, os, json, math, time, hashlib
sys.path.insert(0, os.getcwd())
from freesail import units
from freesail.world import chart as C
import freesail.world.captains as K
from freesail.world.geo import bearing_and_distance
from freesail.world.ground import _draught, _length
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
out, scen, hours = sys.argv[1], sys.argv[2], float(sys.argv[3]); t0 = time.time()
OVER = {}; NOW = {"w": None}
_da = C.Chart.dangers_about; _du = C.Chart.danger_under
def keel_off(pos, heading, length, f):
    hx, hy = math.sin(heading) * 0.5 * length, math.cos(heading) * 0.5 * length
    fx, fy = pos.offset_to(f.position); q = hx * hx + hy * hy
    t = max(-1.0, min(1.0, (fx * hx + fy * hy) / q)) if q > 0 else 0.0
    return math.hypot(fx - t * hx, fy - t * hy)
sf = load_scenario(f"data/scenarios/{scen}.yaml")
w = make_scenario_world(sf, seed=int(os.environ["SEED"]) if os.environ.get("SEED") else None); begin(w, sf); NOW["w"] = w
AG = {}; PL = []; name = lambda h: getattr(getattr(h, "ship", None), "name", None) or h.id
NEAR = {}
while w.clock.tick < hours * 3600:
    w.run(5); t = w.clock.tick
    for h in list(w.hulls.values()):
        if h.position is None or w.chart is None: continue
        k = name(h)
        length, draught = _length(h.ship), _draught(h.ship)
        if t % 60 == 0 or k not in NEAR: NEAR[k] = _da(w.chart, h.position, 1500.0)
        for f in NEAR[k]:
            off = keel_off(h.position, float(getattr(h.ship.dyn, "heading", 0.0)), length, f)
            if off <= (float(f.extent_m) or units.CABLE):
                head = f.head_above_datum_m(); tide = float(getattr(w, "tide_height_m", 0.0) or 0.0)
                water = None if head is None else round(tide - head, 2); key = f"{k} | {f.id}"
                o = OVER.setdefault(key, {"from_h": round(t / 3600, 3), "least_m": 1e9, "extent_m": float(f.extent_m), "head_m": head, "draught_m": draught})
                if off < o["least_m"]: o.update(least_m=round(off), water_m=water, at_h=round(t / 3600, 3), aground=bool((h.ship.extra or {}).get("aground")))
        ag = bool((getattr(h.ship, "extra", None) or {}).get("aground"))
        if ag and k not in AG:
            near = min(((round(keel_off(h.position, float(h.ship.dyn.heading), length, f)), f.id) for f in NEAR[k]), default=None)
            AG[k] = {"tick": t, "at": K.plain_position(h.position), "state": getattr(getattr(h, "captain", None), "state", None), "nearest": near, "off": None}
        if k in AG and not ag and AG[k]["off"] is None: AG[k]["off"] = t
    if t % 3600 == 0: PL.append([t, w.log.digest()[:16], sorted([name(h), None if h.position is None else round(h.position.lat_deg, 6), None if h.position is None else round(h.position.lon_deg, 6)] for h in w.hulls.values())])
last = [f"{e.tick} {e.kind} {e.text[:160]}" for e in w.log if e.kind in ("lookout.land_ahead", "port.pilot_warns", "ship.aground") or "passes the" in e.text or "crosses the" in e.text]
json.dump({"scen": scen, "aground": AG, "over": OVER, "places": PL, "danger_lines": last, "digest": w.log.digest(), "wall": round(time.time() - t0)}, open(out, "w"))
print(scen, round(time.time() - t0), "s", w.log.digest()[:16], "AGROUND", json.dumps(AG, ensure_ascii=False), "OVER", json.dumps(OVER, ensure_ascii=False), flush=True)
