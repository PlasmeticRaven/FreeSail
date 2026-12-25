"""A trader never of any set, awake off Falmouth, asleep, sold, sailed for Plymouth, woken: whose marks?"""
from freesail.world.crews import demote, mirror_far
from freesail.world.geo import destination, bearing_and_distance as bd
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf = load_scenario("data/scenarios/prize-home.yaml")
sf.scenario.position = {"lat_deg": 50.02, "lon_deg": -4.95}; sf.scenario.ships[0]["position"] = {"lat_deg": 50.016, "lon_deg": -4.946}
sf.scenario.business = "off"
w = make_scenario_world(sf); begin(w, sf); w.run(121)
p = destination(w.players.position, 120.0, 900.0); d = lambda x: "%d %.2f" % (int(abs(x)), (abs(x) % 1) * 60)
for o in (f'ship: a merchant brig "Nancy" of britain at {d(p.lat_deg)} N {d(p.lon_deg)} W, bound for Falmouth',
          'ship "Nancy": intent trade 60 tons of wine from Plymouth to Falmouth'):
    assert w.world_order(o, "me").data["result"] == "done"
w.run(480); v = w.vessels.find("Nancy"); c = v.crew.captain; b = v.brain
m = lambda: [l.words for l in c.legs[c.leg_i:]]
print("awake", v.crew.awake, c.state, m())
w.scenario.crewed = {"range_nm": -2.0}; demote(w, v)
n = 0
while not ("Falmouth to" in b.intent.words and b.state == "on passage" and bd(v.position, w.ports.ports["falmouth"].outer_road.position)[1] > 5 * 1852) and n < 30 * 60:
    n += 1; w.clock.tick += 60; b.tick(); v.tick(w, 60.0); mirror_far(v.crew)
print("%.1f h asleep, bound: %s; her far marks %s" % (n / 60, b.intent.words, [k[2] for k in v.plan if k[0] == "to"]))
w.scenario.crewed = {"range_nm": 200.0}; w.run(300)
print("woken", v.crew.awake, c.state, c.intent.words, "his marks", m(), "%.1f miles from the anchorage" % (bd(v.position, w.ports.ports["falmouth"].anchorage.position)[1] / 1852))
