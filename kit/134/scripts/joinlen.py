"""How long is the plan from each place near a port's road: whole, joined as 96c23cc1, joined and the land asked,
and with a second look (no land, no danger on the line). usage: joinlen.py RADIUS_NM PORT..."""
import sys
import tests.test_prize_home as T
from freesail import units
from freesail.world import captains as C, ships
from freesail.world.geo import bearing_and_distance as bd, destination
from freesail.world.ships import land_crossing
from freesail.world.scenarios import load_scenario, make_scenario_world
rad = float(sys.argv[1]); w = make_scenario_world(load_scenario(T.HOME)); N = units.NAUTICAL_MILE; pl = C.Planner(w)
tup = lambda legs: [("to", l.position, l.words) for l in legs]
def long(at, legs):
    s = 0; a = at
    for l in legs: s += bd(a, l.position)[1]; a = l.position
    return s/N
def second(at, legs):
    road = next((i for i, l in enumerate(legs) if l.kind == "road"), 0)
    for i in range(road, 0, -1):
        m, b = legs[i], legs[i-1]
        if not (m.port and b.port): break
        if bd(at, m.position)[1] < bd(b.position, m.position)[1] and not land_crossing(w, at, [("to", m.position)]) and pl.clear(at, m.position, 0.0, 0.0): return legs[i:]
    return legs
real = ships.land_crossing
for port in sys.argv[2:]:
    P = w.ports.ports.get(port)
    if P is None: print(port, "not here"); continue
    road = P.outer_road.position; it = C.read_intent(w, f"bound for {P.name}"); rows = []; n = 0
    for k in range(1, 9):
        for b in range(0, 360, 15):
            at = destination(road, b, rad*k/8*N); d = w.chart.depth_at(at)
            if d is None or d < 4: continue
            n += 1; legs = pl.legs_for(it, at, "")
            ships.land_crossing = lambda *a: ""; old = pl.joining_the_track(at, legs)
            ships.land_crossing = real; new = pl.joining_the_track(at, legs)
            two = second(at, legs) if new == legs else new
            rows.append((round(rad*k/8, 2), b, bool(real(w, at, tup(old))), long(at, legs), long(at, old), long(at, new), long(at, two), bool(real(w, at, tup(new))), bool(real(w, at, tup(two))), bool(real(w, at, tup(legs)))))
    dry = [r for r in rows if r[2]]
    print(f"{port}: {n} places; over the land: whole {sum(r[9] for r in rows)}, old {len(dry)}, new {sum(r[7] for r in rows)}, second look {sum(r[8] for r in rows)}; whole track taken: old {sum(r[4]==r[3] for r in rows)}, new {sum(r[5]==r[3] for r in rows)}, second look {sum(r[6]==r[3] for r in rows)}; more than 50 miles: old {sum(r[4]>50 for r in rows)}, new {sum(r[5]>50 for r in rows)}, second {sum(r[6]>50 for r in rows)}")
    for r in rows:
        if r[2] or r[5] > r[4] + .1: print("   %.2f %03d  whole %.0f | old %.1f%s | new %.1f%s | second look %.1f%s" % (r[0], r[1], r[3], r[4], " DRY" if r[2] else "", r[5], " DRY" if r[7] else "", r[6], " DRY" if r[8] else ""))
