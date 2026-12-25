"""A save with a prize let go, made on an older tip and opened on this one, by checkpoint and by
replay, beside the game that was never saved. usage: saves221.py make|open SCENE FILE [replay]
SCENE: awake (let go, awake), asleep (let go, then at far detail), company (let go while asleep in
company). cwd the worktree, PYTHONPATH=.:tests"""
import sys
from pathlib import Path
from freesail import units
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.geo import bearing_and_distance as bd
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
do, scene, path = sys.argv[1], sys.argv[2], Path(sys.argv[3])
def body(w): return next((v for v in w.vessels.vessels if v.name == "Deux Frères"), None)
def tell(w, tag, n):
    v = body(w); road = w.dealings.ports["falmouth"].outer_road.position
    if v is None: print(tag, w.clock.tick, "SHE IS GONE FROM THE SEA")
    else:
        c = v.crew; b, d = bd(road, v.position)
        print(tag, w.clock.tick, "| awake", bool(c and c.awake), "| state", v.state, "| road %.2f nm %03.0f" % (d/units.NAUTICAL_MILE, b), "| %.4f %.4f" % (v.position.lat_deg, v.position.lon_deg), "| plan", [p[2] if p[0] == "to" else p[0] for p in v.plan], "| court", (v.prize or {}).get("court_due"), "| in set", str(v.id) in w.squadrons.commanded_by(w.players.id).members, "| done", v.done)
    for e in w.log[n:]:
        if e.kind.startswith(("squadron", "prize.")): print("     ", e.tick, e.kind, e.text[:150])
LATER = 3*3600
if do == "make":
    sf = load_scenario("data/scenarios/prize-home.yaml")
    sf.scenario.position = {"lat_deg": 50.045, "lon_deg": -4.985}
    sf.scenario.ships[0]["position"] = {"lat_deg": 50.041, "lon_deg": -4.981}
    if scene == "company":  # the officer's reader's scene (anchor-31/asleep_let_go.py)
        sf.scenario.position = {"lat_deg": 49.98, "lon_deg": -4.99}
        sf.scenario.ships[0]["position"] = {"lat_deg": 49.976, "lon_deg": -4.986}
        sf.scenario.wind_from_deg, sf.scenario.wind_speed_kn = 200.0, 16.0
    sf.scenario.business = "off"
    if scene == "asleep": sf.scenario.crewed = {"range_nm": 2.5}
    w = make_scenario_world(sf); begin(w, sf); w.run(121)
    if scene == "company": w.scenario.crewed = {"range_nm": -2.0}; w.submit("steer north")
    def gone(): 
        v = body(w); return v is None or str(v.id) not in w.squadrons.commanded_by(w.players.id).members
    while not gone() and w.clock.tick < 5*3600: w.run(60)
    if scene == "asleep":
        w.submit("steer south"); 
        while body(w) is not None and body(w).crew.awake and w.clock.tick < 6*3600: w.run(60)
    w.run(300); tell(w, "saved at", 0)
    n = len(w.log); replay.save_to_file(w, path); w.run(LATER); tell(w, "never saved", n)
else:
    if len(sys.argv) > 4: replay.checkpoint_path(path).rename(str(path) + ".cp.off")
    try:
        w, r = replay.load_report(path, ship_factory, replay_anyway=True)
    finally:
        if len(sys.argv) > 4: Path(str(path) + ".cp.off").rename(replay.checkpoint_path(path))
    print("how", r.how, "| same build", r.same_build, "|", [x[:260] for x in r.words]); n = len(w.log); tell(w, "opened", n); w.run(LATER); tell(w, "sailed on", n)
