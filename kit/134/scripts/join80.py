"""Places within so many miles of a port's outer road: where does the joining line cross the land?
usage: join80.py PORT RADIUS_NM ; cwd a worktree, PYTHONPATH=.:tests"""
import sys
import tests.test_prize_home as T
from freesail import units
from freesail.world import captains as C
from freesail.world.geo import bearing_and_distance as bd, destination
from freesail.world.ships import land_crossing
from freesail.world.scenarios import load_scenario, make_scenario_world
port, rad = sys.argv[1], float(sys.argv[2])
w = make_scenario_world(load_scenario(T.HOME)); N = units.NAUTICAL_MILE
P = w.ports.ports[port]; road = P.outer_road.position; pl = C.Planner(w); it = C.read_intent(w, f"bound for {P.name}")
tup = lambda legs: [("to", l.position, l.words) for l in legs]
n = bad = badw = 0; rows = []
for k in range(1, 7):
    for b in range(0, 360, 15):
        at = destination(road, b, rad*k/6*N); d = w.chart.depth_at(at)
        if d is None or d < 4: continue
        n += 1; legs = pl.legs_for(it, at, ""); j = pl.joining_the_track(at, legs)
        x, y = land_crossing(w, at, tup(j)), land_crossing(w, at, tup(legs))
        badw += bool(y)
        if x: bad += 1; rows.append((k*rad/6, b, round(at.lat_deg, 4), round(at.lon_deg, 4), round(d, 1), [l.words for l in j], x, [l.words for l in legs][-4:], y))
print(port, n, "places;", bad, "with a joined plan over the land;", badw, "with the whole track over the land")
for r in rows: print("  ", r)
if len(sys.argv) > 3:
    for a, b in [(1.0,150),(1.25,180),(1.5,150),(0.75,150),(1.25,210)]:
        at = destination(road, b, a*N); print(a, b, [l.words for l in pl.joining_the_track(at, pl.legs_for(it, at, ""))])
