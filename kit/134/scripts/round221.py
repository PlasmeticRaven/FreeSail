"""The reader's round (s40 `trades`), unforced: a merchant brig let go of a set off Falmouth, put to
far detail, left to herself. usage: round221.py HOURS [wake] ; run in a worktree, PYTHONPATH=.:tests"""
import sys, time
import tempfile, pathlib
from freesail import units
from freesail.world import captains as C
from freesail.world.crews import demote, promote
from freesail.world.geo import bearing_and_distance as bd, destination
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
N = units.NAUTICAL_MILE
hours = float(sys.argv[1]); wake = "wake" in sys.argv
def world():
    sf = load_scenario("data/scenarios/prize-home.yaml")
    sf.scenario.position = {"lat_deg": 50.02, "lon_deg": -4.95}
    sf.scenario.ships[0]["position"] = {"lat_deg": 50.016, "lon_deg": -4.946}
    sf.scenario.business = "off"
    w = make_scenario_world(sf); begin(w, sf); w.run(121); return w
def ll(p): return "%.3f %.3f" % (p.lat_deg, p.lon_deg)
def plan(v): return [str(k[2])[:28] if k[0] == "to" else k[0] for k in v.plan]
def over(w, v):
    ch = C.Planner(w); out = []; at = v.position
    for k in v.plan:
        if k[0] != "to": continue
        if not ch.clear(at, k[1], 0.0, 0.0, 2 * N): out.append("%s: %.0f miles" % (k[2], bd(at, k[1])[1] / N))
        at = k[1]
    return out
w = world(); p = destination(w.players.position, 120.0, 900.0)
d = lambda x: "%d %.2f" % (int(abs(x)), (abs(x) % 1) * 60)
for o in (f'ship: a merchant brig "Nancy" of britain at {d(p.lat_deg)} N {d(p.lon_deg)} W, bound for Falmouth',
          'ship "Nancy": intent trade 60 tons of wine from %s to Falmouth' % ("Brest" if "brest" in sys.argv else "Plymouth")):
    e = w.world_order(o, "me"); print(e.data.get("result"), e.text[:100])
sq = w.squadrons.commanded_by(w.players.id); v = w.vessels.find("Nancy")
print(w.world_order(f'squadron "{sq.name}": join Nancy', "me").data.get("result")); w.run(180)
h = v.crew; print("state", h.captain.state)
print(w.world_order(f'squadron "{sq.name}": detach Nancy', "me").data.get("result")); w.run(300)
print("let go", h.captain._business.get("from_company"), [l.words for l in h.captain.legs])
w.submit("heave to"); w.scenario.crewed = {"range_nm": -2.0}; demote(w, v); b = v.brain; last = None; t0 = time.time(); trips = 0
while w.clock.tick < hours * 3600 and not v.done:
    w.run(600)
    k = (b.state, b.intent.words)
    if k != last:
        print("%5.1f h %s | %s | %s | %s | over the land: %s" % (w.clock.tick / 3600, k[0], k[1], ll(v.position), plan(v), over(w, v)), flush=True)
        if last and k[1] != last[1]: trips += 1
        last = k
    depth = w.chart.depth_at(v.position)
    if depth is None or depth <= 0: print("  ON DRY LAND %5.1f h %s" % (w.clock.tick / 3600, ll(v.position)), flush=True)
    if wake and trips >= 1 and b.state == "on passage" and bd(v.position, w.dealings.ports["falmouth"].outer_road.position)[1] > 6 * N:
        print("WOKEN at", ll(v.position), "bound", b.intent.words, "| near", h.captain.intent.words, "marks", [l.words for l in h.captain.legs[h.captain.leg_i:]], {k: x for k, x in h.captain._business.items() if k in ("from_company", "sold", "sailing", "bought")}, repr(h.captain._departing))
        w.scenario.crewed = {"range_nm": 200.0}; w.run(600); assert h.awake
        c = h.captain; print("after ten minutes awake:", c.state, c.intent.words, "marks", [l.words for l in c.legs[c.leg_i:]], "heading %.0f" % v.heading_deg, ll(v.position), {k: x for k, x in c._business.items() if k in ("from_company", "sold", "sailing", "bought")}, "hold", {k: x for k, x in (C.Perception.read(h).hold or {}).items()})
        w.run(3600); print("an hour on:", c.state, ll(v.position), "heading %.0f" % v.heading_deg, [l.words for l in c.legs[c.leg_i:]])
        break
print("END %.1f h, %s, %s; %.0f s" % (w.clock.tick / 3600, b.state, b.intent.words, time.time() - t0))
