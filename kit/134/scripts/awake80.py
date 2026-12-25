"""A trader let go AWAKE at a place near Plymouth's road where the joining line crosses the land:
old rule beside new. usage: awake80.py old|new OFF_NM BEARING [WINDFROM KN]; cwd a worktree"""
import math, sys
import tests.test_prize_home as T
from freesail import units
from freesail.world import captains as C, ships
from freesail.world.geo import bearing_and_distance as bd, destination, Position
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
mode, off, brg = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); N = units.NAUTICAL_MILE
if mode == "old": ships.land_crossing = lambda *a: ""
if mode == "least":  # the land asked and no more: the mark refused, and the rest as 96c23cc1
    real = C.Planner.clear
    C.Planner.clear = lambda self, a, b, o=C.OFFING_NM, d=C.DANGER_BERTH_NM, e=units.CABLE: False if (o, d) == (0.0, 0.0) else real(self, a, b, o, d, e)
road = Position(50.333, -4.198); sf = load_scenario(T.HOME)
at = destination(road, brg, off*N); his = destination(at, 170.0, 5.0*N); her = destination(at, 170.0, 4.5*N)
sf.scenario.position = {"lat_deg": his.lat_deg, "lon_deg": his.lon_deg}; o = destination(his, 200.0, 0.3*N)
sf.scenario.ships[0]["position"] = {"lat_deg": o.lat_deg, "lon_deg": o.lon_deg}
sf.scenario.business = "off"; sf.scenario.crewed = {"range_nm": 40.0}
if len(sys.argv) > 5: sf.scenario.wind_from_deg, sf.scenario.wind_speed_kn = float(sys.argv[4]), float(sys.argv[5])
w = make_scenario_world(sf); begin(w, sf); w.run(121); w.submit("heave to")
lat, lon = (f"{int(abs(x))} {abs(x) % 1 * 60:.2f}" for x in (her.lat_deg, her.lon_deg))
sq = w.squadrons.commanded_by(w.players.id)
T._ordered(w, f'ship: a merchant brig "Nancy" of britain at {lat} N {lon} W, bound for Plymouth')
T._ordered(w, 'ship "Nancy": intent trade 60 tons of wine from Falmouth to Plymouth')
T._ordered(w, f'squadron "{sq.name}": join Nancy'); w.run(120); T._ordered(w, f'squadron "{sq.name}": detach Nancy'); w.run(240)
v = w.vessels.find("Nancy"); cap = v.crew.captain; assert cap.let_go_for("plymouth") and cap.legs
# set down at the place by hand, her head off the land, her account with her; and his way laid afresh
v.crew._position = v.position = at; v.crew.ship.dyn.heading = math.radians(170.0); v.crew.navigation.set_reckoning(at)
T._ordered(w, 'ship "Nancy": intent trade 60 tons of wine from Falmouth to Plymouth'); w.run(60)
P = w.dealings.ports["plymouth"]; R = P.outer_road.position
b, d = bd(R, v.position); plan = [l.words for l in cap.legs]; t0 = w.clock.tick; ground = None; near = 9.9; end = "still at sea"
while w.clock.tick < t0 + 7*3600:
    w.run(60)
    if v.crew.ship.extra.get("aground") and ground is None: ground = w.clock.tick - t0
    if v.crew.at_anchor: end = "at anchor"; break
    if ground is not None and w.clock.tick - t0 > ground + 3600: end = "aground"; break
b1, d1 = bd(R, v.position); b2, d2 = bd(P.anchorage.position, v.position)
print(mode, off, brg, sys.argv[4:], "| begun %.2f nm %03.0f, awake %s" % (d/N, b, v.crew.awake), "|", plan[:3], "|", end, "after %.1f h" % ((w.clock.tick-t0)/3600), "| %.2f nm from the road, %.2f from the berth" % (d1/N, d2/N), "| aground at", ground, flush=True)
if "log" in sys.argv:
    for e in v.crew.log: print("   ", e.tick, e.kind, e.text[:170])
