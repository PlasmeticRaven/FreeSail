"""A ship of a set asleep, in company, detached by order: is she still in the sea? (run in any tree)"""
import sys
from freesail.world.crews import demote
from freesail.world.geo import destination
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf = load_scenario("data/scenarios/prize-home.yaml")
sf.scenario.position = {"lat_deg": 49.6, "lon_deg": -4.95}
sf.scenario.ships[0]["position"] = {"lat_deg": 49.596, "lon_deg": -4.946}
sf.scenario.business = "off"
w = make_scenario_world(sf); begin(w, sf); w.run(121)
p = destination(w.players.position, 120.0, 900.0); d = lambda x: "%d %.2f" % (int(abs(x)), (abs(x) % 1) * 60)
for o in (f'ship: a merchant brig "Nancy" of britain at {d(p.lat_deg)} N {d(p.lon_deg)} W, bound for Falmouth',
          'ship "Nancy": intent trade 60 tons of wine from Plymouth to Falmouth'):
    print(w.world_order(o, "me").data.get("result"))
sq = w.squadrons.commanded_by(w.players.id); v = w.vessels.find("Nancy")
print(w.world_order(f'squadron "{sq.name}": join Nancy', "me").data.get("result")); w.run(180)
far = "awake" not in sys.argv
if far:
    w.scenario.crewed = {"range_nm": -2.0}; demote(w, v); w.run(120)
print("before:", "awake" if v.crew and v.crew.awake else "asleep", v.brain.state, v.plan[:2], "in the sea", v in w.vessels.vessels, "done", v.done)
n = len(w.log)
print(w.world_order(f'squadron "{sq.name}": detach Nancy', "me").data.get("result"), "plan", v.plan)
w.run(300)
print("five minutes on: brain", v.brain.state, "plan", len(v.plan), "in the sea", v in w.vessels.vessels, "done", v.done)
for e in list(w.log)[n:]:
    if "Nancy" in e.text: print("  said:", e.tick, e.kind, e.text[:160])
