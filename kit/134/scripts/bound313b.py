from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.scenarios import load_scenario, make_scenario_world
sf = load_scenario("data/scenarios/spithead.yaml"); c = make_scenario_world(sf).chart
mark = Position(50 + 44.1/60, -(1 + 3.9/60)); sp = c.find_feature("Spithead").position; sh = c.find_feature("St Helens road").position
nm = lambda a, b: bearing_and_distance(a, b)[1]/1852
for b in range(195, 436, 5):
    rs = []
    for i in range(51, 500, 2):
        p = destination(mark, b % 360, i/100*1852)
        if nm(p, sp) > 3 and nm(p, sh) < 3.5:
            d = c.depth_at(p)
            if d and d > 0.5: rs.append((i/100, round(d/1.8288, 1)))
    print(b % 360, len(rs), rs[:1], rs[-1:], "deepest", max((x[1] for x in rs), default=None))
