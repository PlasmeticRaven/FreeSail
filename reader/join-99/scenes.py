# ruff: noqa
"""Named scenes for the join. bank: St Anthony's and the mud of the Carrick Road and the Sound asked at low water and at high, what the answer says and how
deep it is there then; isle: 7-499's morning at each of its states of way; sweeps: the four places where the sweeps meet the three.  argv: scene.."""
import math, sys
from datetime import datetime, timedelta
sys.path[:0] = [__file__.rsplit("/", 2)[0] + "/last-course-80"]
from play import events
from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.orders import navigation as N
from tests.test_ports import world_at
def said(w, o): e = w.submit(o); print("    ", o, "->", e.kind, "|", e.text[-420:]); return e
if "isle" in sys.argv:
    for kn, run in ((4.0, 1200), (4.0, 300), (0.5, 60), (4.0, 2000)):
        w = make_world(7, "data/ships/frigate-36.yaml", Scenario(start_time=datetime(1809, 5, 12, 5, 20), wind_from_deg=86.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0, position={"lat_deg": 39.858, "lon_deg": 4.315}, region="balearics", ship_heading_deg=151.0, ship_speed_kn=kn)); w.submit("keep her full and by"); w.submit("set plain sail"); w.run(run); print("## the Isle Ayre, after", run, "u", round(w.ship.dyn.u * 1.944, 1)); said(w, "shape a course for 39 52 n 3 40 e"); t = w.clock.tick
        for _ in range(60):
            w.run(60)
            if events(w, "ship.aground"): break
        print("      ashore", [(x.tick - t, x.text[:80]) for x in events(w, "ship.aground")], [(x.tick - t, x.text[:260]) for x in w.log if x.tick >= t and x.kind in ("helm.course_given", "ship.tacked", "ship.wore")][:4])
if "sweeps" in sys.argv:
    def xeb(kn, head=68.0): 
        w = world_at({"lat_deg": 49.6, "lon_deg": -5.4}, wind=0.0, wind_kn=kn, speed=3.0 if kn > 3 else 1.0, ship="data/ships/xebec.yaml", heading=head); w.submit("set plain sail"); w.run(300); return w
    def calm(w):
        w.scenario.wind_speed_kn = 0.0
    for name, kn, orders in (
        ("going about, a course given, then her sweeps", 10.0, (("tack ship", 8), ("steer SE", 2), ("sweep her", 900))),
        ("by the wind, a course she cannot lie, her sweeps, and a later course", 2.0, (("steer N", 5), ("steer E", 5), ("sweep her", 900))),
        ("the same, no later course", 2.0, (("steer N", 5), ("sweep her", 900))),
        ("the same, and she is hove to after", 2.0, (("steer N", 5), ("heave to", 5), ("sweep her", 900))),
        ("the same by a course shaped", 2.0, (("shape a course for 50 30 n 5 24 w", 5), ("shape a course for 49 36 n 4 30 w", 5), ("sweep her", 900))),
        ("at her sweeps, a course across the eye", 1.0, (("sweep her", 600), ("steer W", 900))),
        ("at her sweeps, put about", 1.0, (("sweep her", 600), ("tack ship", 900)))):
        w = xeb(kn); print("##", name); t = w.clock.tick
        for o, n in orders: said(w, o); w.run(n)
        print("       heads", round(math.degrees(w.ship.dyn.heading)) % 360, "u", round(w.ship.dyn.u * 1.944, 1), "| kept", {k: w.ship.extra.get(k) for k in (N.SWEEPS_COURSE, N.COURSE_PENDING) if w.ship.extra.get(k)}, "|", [(x.tick - t, x.text[:170]) for x in w.log if x.tick >= t and x.kind in ("helm.course_given", "helm.course_held")])
