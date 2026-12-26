"""The whole log of one of the 42 between two minutes, with place, course, speed and depth each minute. clog.py FROM TO <the runner's arguments>"""
import sys, os; sys.path.insert(0, os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import chart as CH; from freesail.world.ports import load_port, port_files
from freesail.world.geo import Position as Q, bearing_and_distance as BD
fr, to = int(sys.argv[1]), int(sys.argv[2]); a = sys.argv[2:]; way, k, dest, ship = a[1:5]; wind = float(a[5]); hour = int(a[6]); at = Q(*map(float, a[8].split(',')))
c0 = CH.load_chart('atlantic-east'); p = load_port(port_files()[k], c0); A = p.anchorage.position; O = p.outer_road.position; hd = BD(at, O)[0]
w = make_world(7, f'data/ships/{ship}.yaml', Scenario(start_time=datetime(1805, 6, 12, hour, 0), wind_from_deg=wind, wind_speed_kn=12.0, gustiness=0.0, variability=0.0, position={"lat_deg": at.lat_deg, "lon_deg": at.lon_deg}, chart='atlantic-east', ports=[k, dest], nation='denmark', ship_heading_deg=hd, ship_speed_kn=4.0))
w.captain.set_intent('bound for ' + w.dealings.ports[k].name)
print("road", O, "anchorage", A, "ship's marks", [(m, getattr(getattr(p, m, None), "position", None)) for m in ("outer_road", "pilot_ground", "anchorage")])
n = len(list(w.log))
for m in range(1, to + 1):
    w.run(60); q = w.position; d = w.chart.depth_at(q); L = list(w.log)
    if m >= fr:
        c = w.captain
        print(f"[{m}] {q.lat_deg:.4f} {q.lon_deg:.4f} hdg {w.readings.value('heading_deg') if False else ''} depth {d and round(d,1)} m; road {BD(q,O)[0]:.0f} {BD(q,O)[1]/1852:.2f}, anch {BD(q,A)[0]:.0f} {BD(q,A)[1]/1852:.2f}; state {c.state}; business {({b: c._business.get(b) for b in ('off_the_deep','lies_to_till','for_the_pilot','refused_for_the_ground') if c._business.get(b)})}; doing {w.readings.value('manoeuvre_in_hand')}")
        for e in L[n:]:
            if e.kind not in ("clock.glass", "clock.bell"): print("     ", e.tick // 60, e.kind, "|", e.text[:260].replace("\n", " "))
    n = len(L)
    if w.ground.aground: break
