"""As clog.py, but what the hands are at, minute by minute: speed, helm, manoeuvre, the runner's work and what each waits for."""
import sys, os; sys.path.insert(0, os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import chart as CH; from freesail.world.ports import load_port, port_files
from freesail.world.geo import Position as Q, bearing_and_distance as BD
fr, to = int(sys.argv[1]), int(sys.argv[2]); a = sys.argv[2:]; way, k, dest, ship = a[1:5]; wind = float(a[5]); hour = int(a[6]); at = Q(*map(float, a[8].split(',')))
c0 = CH.load_chart('atlantic-east'); p = load_port(port_files()[k], c0); O = p.outer_road.position; hd = BD(at, O)[0]
w = make_world(7, f'data/ships/{ship}.yaml', Scenario(start_time=datetime(1805, 6, 12, hour, 0), wind_from_deg=wind, wind_speed_kn=12.0, gustiness=0.0, variability=0.0, position={"lat_deg": at.lat_deg, "lon_deg": at.lon_deg}, chart='atlantic-east', ports=[k, dest], nation='denmark', ship_heading_deg=hd, ship_speed_kn=4.0))
w.captain.set_intent('bound for ' + w.dealings.ports[k].name)
seen = {}
C = type(w.captain)
import freesail.world.captains as CP
o = CP.Captain._lies_to
def spy(self, leg, p):
    r = o(self, leg, p); seen["p"] = p; seen["r"] = r; return r
CP.Captain._lies_to = spy
for m in range(1, to + 1):
    w.run(60)
    if m >= fr:
        q = seen.get("p"); R = (w.ship.extra or {}).get("evolutions")
        print(f"[{m}] {w.readings.value('speed_kn') if False else ''} kn {q and round(q.speed_kn,1)} hdg {q and round(q.heading_deg)} man {q and q.manoeuvre!r} lies_to {seen.get('r')} hove_to {bool((w.ship.extra or {}).get('hove_to'))} work {q and q.work_in_hand}")
        for i in list(getattr(R, "instances", []) or []): print("       ", i.evo.id, getattr(i, "params", None) and str(i.params)[:80], "started", getattr(i, "started", None), "wait", str(getattr(i, "waiting_for", None) or getattr(i, "wait", None))[:80], "hands", getattr(i, "hands", None) if not isinstance(getattr(i, "hands", None), (list, dict, set)) else len(i.hands))
    if w.ground.aground: break
