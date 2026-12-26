"""Case 13, the captor's day read by the half hour: cap13.py HOURS (run in a tree). The day captive.yaml as shipped, the parole given."""
import os, sys
sys.path.insert(0, os.getcwd())
from freesail import units
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf = load_scenario("data/scenarios/%s.yaml" % os.environ.get("SCEN", "captive")); w = make_scenario_world(sf); begin(w, sf)
WHO = os.environ.get("WHO", "didon")
w.run(240)
if os.environ.get("PAROLE"):
    w.order(os.environ["PAROLE"])
H = float(sys.argv[1]); t0 = w.clock.tick; last = 0
SH = lambda i: i.replace("mizzen", "mz").replace("fore.", "f.").replace("main.", "m.").replace("topgallant", "tg").replace("topsail", "ts").replace("course", "co").replace("topmast_staysail", "tms").replace("spanker", "sp")
def clk():
    s = 14 * 3600 + w.clock.tick; return "d%d %02d:%02d" % (s // 86400, s % 86400 // 3600, s % 3600 // 60)
def look():
    d = next((v for v in w.vessels.vessels if v.id == WHO), None)
    if d is None: return print(w.clock.tick, "no didon")
    sq = next((s for s in w.squadrons.sets if s.commander == WHO), None)
    c = d.crew; cap = getattr(c, "captain", None) if c else None
    hu = next((h for k, h in w.hulls.items() if str(k) == WHO or str(getattr(getattr(h, "ship", None), "name", "")).endswith(d.name)), None)
    sh = getattr(hu, "ship", None)
    cap = getattr(hu, "captain", None) or cap
    sails = [f"{SH(s.id)}{'/' + str(s.reefs) if s.reefs else ''}" for s in sh.sails.values() if s.state.name == "SET"] if sh is not None else None
    wf, wm = d._wind_at(w); kn = units.ms_to_knots(wm)
    off = dict((k, round(v / units.CABLE, 1)) for k, v in sq.off_station_m.items()) if sq else None
    cap_kn = sq.pace_cap_kn(w, float(d.heading_deg), wf, kn) if sq and sq.commander == WHO else None
    print(w.clock.tick, clk(), "| %.3f %.3f" % (d.position.lat_deg, d.position.lon_deg), "hdg %.0f" % d.heading_deg, "sp %.1f" % d.speed_kn, "pace", None if cap_kn is None else round(cap_kn, 1), "| wind %.0f %.0f kn" % (wf, kn), "|", getattr(cap, "state", None), "| off cables", off, "|", " ".join(sails) if sails is not None else "far", flush=True)
seen = 0
while w.clock.tick - t0 < H * 3600:
    look()
    w.run(int(os.environ.get('EVERY', '1800')))
look()
