"""lots.py SEED N OUT: N games by lot, by more doors than the earlier readers' (a course shaped, a
chase's want, box-hauling and a short round by name, belaying, hands called to sail), in the road
and at sea, winds and ships by lot. The same seed draws the same games on every tree."""
import json
import random
import sys
import traceback

from play import DEG, give, scene

seed, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
SHIPS = ["frigate-36"] * 3 + ["topsail-schooner", "lugger", "cutter", "xebec", "brig"]
MID = ["heave to", "fill away", "tack ship", "wear ship", "boxhaul", "wear short round",
       "box her off", "keep her full and by", "bear away two points", "come up a point", "luff",
       "steady", "helm a-weather", "belay that", "belay all work", "shape a course for Ushant",
       "shape a course for Plymouth", "lie a-try", "reef the topsails", "furl the mainsail",
       "set the courses", "all hands", "steer two points to larboard"]
COURSES = list(DEG)
got = []
for g in range(n):
    r = random.Random(seed * 1000 + g)
    where = r.choice(["road", "larboard", "starboard"])
    ship = r.choice(SHIPS)
    wind = 22.5 * r.choice([0, 0, 1, 15, 14, 2]) if where == "road" else 22.5 * r.randrange(16)
    kn = r.choice([6.0, 12.0, 12.0, 20.0])
    aweigh = r.choice([0, 120, 240, 420])
    work = r.choice([None, "reef the topsails", "furl the mainsail"])
    orders = []
    for _ in range(r.choice([1, 2, 3, 4])):
        orders.append("steer " + r.choice(COURSES) if r.random() < 0.5 else r.choice(MID))
    orders.append("steer " + r.choice(COURSES))
    gaps = [r.choice([2, 20, 45, 90, 150]) for _ in orders]
    game = dict(g=g, where=where, ship=ship, wind=wind, kn=kn, aweigh=aweigh, work=work,
                orders=list(zip(orders, gaps, strict=True)))
    try:
        game |= give(scene(where, ship, wind, kn, work=work, aweigh=aweigh), game["orders"])
    except Exception:
        game["error"] = traceback.format_exc()[-1500:]
    got.append(game)
    json.dump(got, open(out, "w"), default=str)
print(seed, n, "errors", sum("error" in x for x in got))
