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
NEAR = {}; ANCH = []; SEEN = {}
GIVEN = []; FALSE = {}
_give = K.Captain.give
def give(self, text, *aa, **kk):
    why = str(kk.get("why") or "")
    if "serve" in why and ("anchor" in text or "heave to" in text): GIVEN.append([self.world.clock.tick, getattr(self.world.ship, "name", None), text, why[:200], self.state])
    return _give(self, text, *aa, **kk)
K.Captain.give = give
def false_anchor(t):
    """Fault 374: a hull whose captain's state says that she lies at an anchor or in port, while no anchor holds her and none is being let go."""
    for h in list(w.hulls.values()):
        cap = getattr(h, "captain", None)
        if cap is None or getattr(h, "world_shape", None) == "x": continue
        st = getattr(cap, "state", None)
        if st not in ("at anchor", "in port"): continue
        down = bool(getattr(h, "at_anchor", False)); ag = bool((getattr(h.ship, "extra", None) or {}).get("aground"))
        if down or ag: continue
        v = getattr(getattr(h.ship, "dyn", None), "u", None)
        moored = bool((getattr(h.ship, "extra", None) or {}).get("moored") or (getattr(h.ship, "extra", None) or {}).get("mooring"))
        r = FALSE.setdefault(f"{name(h)} | {st}", {"from": t, "minutes": 0, "moored": moored, "spans": []})
        r["minutes"] += 1
        if r["spans"] and t - r["spans"][-1][1] <= 60: r["spans"][-1][1] = t
        else: r["spans"].append([t, t, None if v is None else round(float(v), 2)])
def anchor_lines(t):
    """Every line of every hull's own log that speaks of an anchor (faults 357 and 359): the order, by whom, the refusal, the bringing up; with her place off the nearest port's anchorage."""
    for hid, h in list(w.hulls.items()):
        log = getattr(h, "log", None)
        if log is None: continue
        i = SEEN.get(hid, 0); n = len(log)
        if n < i: i = 0
        SEEN[hid] = n
        for e in log[i:n] if isinstance(log, list) else list(log)[i:n]:
            if "anchor" not in e.text.lower() or e.kind.startswith(("lookout", "captain.plan", "clock")): continue
            port = None
            if h.position is not None and getattr(h, "dealings", None) is not None:
                port = min(((round(bearing_and_distance(h.position, q.anchorage.position)[1]), pid) for pid, q in h.dealings.ports.items()), default=None)
            ANCH.append([e.tick, name(h), e.kind, str(getattr(e, "actor", "") or ""), e.text[:220], getattr(getattr(h, "captain", None), "state", None), port, getattr(h, "shape", None)])
while w.clock.tick < hours * 3600:
    w.run(5); t = w.clock.tick; anchor_lines(t)
    if t % 60 == 0: false_anchor(t)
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
json.dump({"scen": scen, "aground": AG, "over": OVER, "places": PL, "danger_lines": last, "anchorings": ANCH, "given374": GIVEN, "false374": FALSE, "digest": w.log.digest(), "wall": round(time.time() - t0)}, open(out, "w"))
print(scen, round(time.time() - t0), "s", w.log.digest()[:16], "AGROUND", json.dumps(AG, ensure_ascii=False), "OVER", json.dumps(OVER, ensure_ascii=False), flush=True)
