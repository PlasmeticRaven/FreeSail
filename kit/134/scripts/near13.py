"""The captor's last leg into her port: near13.py SCENFILE WHO HOURS EVERY_S (run in a tree). Prints her place, depth under her, state, and every line of her log."""
import os, sys
sys.path.insert(0, os.getcwd())
from freesail import units
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf = load_scenario(sys.argv[1]); w = make_scenario_world(sf); begin(w, sf); w.run(240)
WHO, H, EV = sys.argv[2], float(sys.argv[3]), int(sys.argv[4]); t0 = w.clock.tick; seen = 0
def hull():
    for k, h in w.hulls.items():
        if str(k) == WHO: return h
while w.clock.tick - t0 < H * 3600:
    d = w.vessels.get(WHO); h = hull(); sh = getattr(h, "ship", None); cap = getattr(h, "captain", None) or getattr(d.crew, "captain", None)
    try: dep = w.chart.depth_at(d.position.lat_deg, d.position.lon_deg)
    except TypeError: dep = w.chart.depth_at(d.position)
    log = list(getattr(d.crew, "log", []) or [])
    for e in log[seen:]:
        if "crew." not in e.kind: print("    ", e.tick, e.kind, e.text[:230], flush=True)
    seen = len(log)
    print(w.clock.tick, "%.4f %.4f" % (d.position.lat_deg, d.position.lon_deg), "hdg %.0f sp %.1f" % (d.heading_deg, d.speed_kn), "depth", dep if isinstance(dep, (int, float)) else getattr(dep, "depth_m", dep), "|", getattr(cap, "state", None), "|", [getattr(l, "name", l) for l in getattr(cap, "legs", [])[getattr(cap, "leg_i", 0):]][:4], "| aground", (getattr(sh, "extra", None) or {}).get("aground"), flush=True)
    w.run(EV)
