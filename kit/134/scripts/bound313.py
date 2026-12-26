import math
from freesail import units
from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.scenarios import load_scenario, make_scenario_world
sf = load_scenario("data/scenarios/spithead.yaml"); w = make_scenario_world(sf); c = w.chart
mark = Position(50 + 44.1/60, -(1 + 3.9/60)); sp = c.find_feature("Spithead").position; sh = c.find_feature("St Helens road").position
nm = lambda a, b: (round(bearing_and_distance(a, b)[0], 1), round(bearing_and_distance(a, b)[1]/1852, 3))
print("mark->Spithead", nm(mark, sp), "St Helens->mark", nm(sh, mark), "mark->St Helens", nm(mark, sh), "St Helens->Spithead", nm(sh, sp))
print("bearing FROM the mark; least distance from the mark (miles) at which the order holds (over 3 from Spithead, over 0.5 from the mark, under 3.5 from St Helens), and depth there; same with 2.8")
for b in range(0, 360, 15):
    out = []
    for lim in (3.0, 2.8):
        r = None
        for i in range(51, 400):
            p = destination(mark, b, i/100*1852)
            if nm(p, sp)[1] > lim and nm(p, sh)[1] < 3.5: r = i/100; break
        d = c.depth_at(destination(mark, b, r*1852)) if r else None
        out.append((r, d if d is None else round(d/1.8288, 1)))
    print(b, *out)
