"""On which hand and how near she went by the mark between the Dean and the Warner: side.py YAML OUT (cwd = the tree)."""
import sys
from freesail.world.geo import Position, bearing_and_distance
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf = load_scenario(sys.argv[1]); w = make_scenario_world(sf); begin(w, sf)
mark = Position(50 + 44.1 / 60, -(1 + 3.9 / 60)); rows = []; turned = None; seen = 0
def bd(p): b, d = bearing_and_distance(mark, p); return round(b), round(d / 1852, 3)
while w.clock.tick < 27.5 * 3600:
    w.run(60); t = w.clock.tick
    if t < 86400: seen = len(w.log); continue
    ev = list(w.log)[seen:]; seen += len(ev)
    acc = w.navigation.account_now()
    rows.append((t, *bd(w.position), *bd(acc), round(w.position.lat_deg, 5), round(w.position.lon_deg, 5)))
    for e in ev:
        if "By standing order 'between the Dean and the Warner'" in e.text: turned = e.tick
    if any(e.kind == "ship.aground" for e in ev) or (turned and t > turned + 900): break
with open(sys.argv[2], "w") as f:
    for r in rows: print(*r, file=f)
n = min(rows, key=lambda r: r[2]); a = min(rows, key=lambda r: r[4])
at = next((r for r in rows if turned and r[0] >= turned), None)
print(sys.argv[1].split("/")[-1], "turned", turned, "| nearest in truth: tick, bearing from the mark, miles", n[0], n[1], n[2], "| nearest by account", a[0], a[3], a[4],
      "| at the turn: true, account", at and at[1:5], "| aground", [e.tick for e in w.log if e.kind == "ship.aground"])
