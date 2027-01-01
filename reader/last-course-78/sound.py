"""The must in another road (Plymouth Sound), by other ships, and by a chase's neighbour: a course
steered, its wear waiting, then a course shaped. And the same by `steer`, which asks no room."""
from datetime import datetime

from play import give, show

from tests.test_ports import THE_SOUND, at_anchor_in

for ship in ("frigate-36", "merchant-brig"):
    for wind in (0.0, 337.5, 22.5):
        for second in ("shape a course for Ushant", "shape a course for Falmouth", "steer SSW"):
            w = at_anchor_in(THE_SOUND, ship=f"data/ships/{ship}.yaml", heading=0.0, wind=wind,
                             start=datetime(1805, 6, 14, 10, 0))
            w.submit("get under way")
            for _ in range(240):
                if not w.at_anchor:
                    break
                w.run(10)
            w.run(240)
            r = give(w, [("steer S", 40), (second, 0)], after=2700)
            r["said"] = [(s[0], s[1], s[2], s[3][-260:]) for s in r["said"]]
            r["log"] = [e for e in r["log"] if e[1] != "helm.set"]
            show(f"Sound {ship} wind {wind} S then {second}", r)
