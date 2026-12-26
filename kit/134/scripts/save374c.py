"""374: a game saved with the mark of the deep on him, saved again as she heaves to, and again as she lies to with the glass out; each opened by checkpoint and by replay and sailed on to the same second as the game never saved. The voyage is given in the scenario and by order, so that a replay has it."""
import sys, os; sys.path[:0] = [os.getcwd(), "tests"]
from datetime import datetime
from freesail.api.session import make_world, ship_factory
from freesail.core import replay
from freesail import units
from freesail.core.world import Scenario
from freesail.world.geo import Position, destination
import tempfile, pathlib
SCH = "data/ships/topsail-schooner.yaml"
def palma():
    at = destination(Position(28.6820, -17.7610), 120.0, 1.5 * units.NAUTICAL_MILE)
    return make_world(7, SCH, Scenario(start_time=datetime(1805, 6, 12, 9, 40), wind_from_deg=45.0, wind_speed_kn=12.0, gustiness=0.0, variability=0.0, position={"lat_deg": at.lat_deg, "lon_deg": at.lon_deg}, region="canaries", ports=["santa-cruz-de-la-palma"], ship_heading_deg=300.0, intent="bound for Santa Cruz de la Palma"))
def gib():
    return make_world(7, SCH, Scenario(start_time=datetime(1805, 6, 12, 21, 0), wind_from_deg=270.0, wind_speed_kn=12.0, gustiness=0.0, variability=0.0, position={"lat_deg": 36.10, "lon_deg": -5.385}, region="strait", ports=["gibraltar"], ship_heading_deg=30.0, intent="bound for Gibraltar"))
def orot():
    w = make_world(7, SCH, Scenario(position={"lat_deg": 28.6, "lon_deg": -16.6}, region="canaries", ports=["orotava"])); road = w.dealings.ports["orotava"].outer_road.position
    at = destination(road, 270.0, 4 * units.NAUTICAL_MILE)
    return make_world(7, SCH, Scenario(start_time=datetime(1805, 6, 12, 20, 0), wind_from_deg=180.0, wind_speed_kn=12.0, gustiness=0.0, variability=0.0, position={"lat_deg": at.lat_deg, "lon_deg": at.lon_deg}, region="canaries", ports=["orotava"], ship_heading_deg=90.0, intent="bound for Port Orotava"))
KEEP = ("off_the_deep", "lies_to_till", "for_the_pilot", "refused_for_the_ground", "refused_at", "chart_out_m", "account_out")
def state(x): return x.log.digest()[:16], x.captain.state, bool(x.at_anchor), round(x.position.lat_deg, 6), round(x.position.lon_deg, 6)
def doing(x): return str(x.readings.value("manoeuvre_in_hand"))
WHEN = {
    "the deep": lambda x: x.captain._business.get("off_the_deep"),
    "heaving to": lambda x: doing(x) == "heaving to" and x.captain._business.get("lies_to_till"),
    "refused": lambda x: x.captain._business.get("refused_for_the_ground"),
    "lying to, the glass out": lambda x: doing(x) == "hove to" and x.captain._business.get("lies_to_till"),
}
for name, build in (("palma", palma), ("gibraltar", gib), ("orotava", orot)):
    w = build(); w.submit("set plain sail")
    end = 3 * 3600; saves = []
    todo = dict(WHEN)
    while w.clock.tick < end:
        w.run(20)
        for k in list(todo):
            if todo[k](w):
                todo.pop(k); d = pathlib.Path(tempfile.mkdtemp()); replay.save_to_file(w, d / "a.json")
                saves.append((k, w.clock.tick, {b: w.captain._business.get(b) for b in KEEP}, d / "a.json"))
    ref = state(w)
    print(name, "NEVER OPENED AGAIN:", ref, [(e.tick, e.text[:50]) for e in w.log if e.kind in ("ship.hove_to", "ship.anchored", "ship.aground")], "no save at:", list(todo), flush=True)
    for k, t, kept, f in saves:
        cp = replay.checkpoint_path(f); had = cp.exists()
        for how_ in ("checkpoint", "replay"):
            if how_ == "replay" and cp.exists(): cp.unlink()
            a, how = replay.load(f, ship_factory)
            same_kept = {b: a.captain._business.get(b) for b in KEEP} == kept
            a.run(end - a.clock.tick)
            print("  ", k, "at", t, how_, "(checkpoint written: %s; loaded: %s)" % (had, how), "kept the same:", same_kept, "ends the same:", state(a) == ref, "" if state(a) == ref else state(a), flush=True)
