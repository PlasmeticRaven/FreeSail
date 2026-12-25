"""Along each port's own track in: is the straight line from a place on it, or a cable or three to
either side of it, to the next mark called land by `land_crossing` (the first and last cable not
tried), or not clear by `Planner.clear(.., 0, 0)`?"""
import sys, collections
sys.path[:0] = ['.', 'tests']
from freesail import units
from freesail.world import captains as C, ships
from freesail.world.geo import bearing_and_distance as bd, destination as dest
from freesail.world.scenarios import load_scenario, make_scenario_world
from pathlib import Path
seen = set()
for scen in sys.argv[1:]:
    w = make_scenario_world(load_scenario(scen))
    pl = C.Planner(w)
    for key, port in sorted(w.ports.ports.items()):
        if key in seen: continue
        seen.add(key)
        try:
            legs = pl.legs_for(C.read_intent(w, f"bound for {port.name}"), dest(port.anchorage.position, 200.0, 60*1852), "", {})
        except Exception as e:
            print(key, 'no plan', type(e).__name__, str(e)[:80]); continue
        legs = [l for l in legs if l.port]
        land = nc = n = 0; where = collections.Counter()
        for a, b in zip(legs, legs[1:]):
            brg, d = bd(a.position, b.position)
            for f in (0.0, .1, .25, .4, .55, .7, .85, .95):
                on = dest(a.position, brg, d*f)
                for side, off in ((0, 0), (90, 185), (-90, 185), (90, 550), (-90, 550)):
                    at = dest(on, brg+side, off) if off else on
                    n += 1
                    L = bool(ships.land_crossing(w, at, [("to", b.position, b.words)]))
                    K = not pl.clear(at, b.position, 0.0, 0.0)
                    land += L; nc += K
                    if L or K: where[(b.words, 'land' if L else '', 'notclear' if K else '')] += 1
        print(key, 'marks', len(legs), 'tried', n, 'land', land, 'notclear', nc, dict(where), flush=True)
