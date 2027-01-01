# ruff: noqa
"""650 at Falmouth: `shape a course for X` alone as she weighs, at four times, in the winds she can lie
there with, two ships; and the Black Rock scene. argv: ships.."""
import sys

from play import give, scene, show

for ship in sys.argv[1:]:
    for wind in (0.0, 20.0, 337.5, 45.0):
        for a in (0, 120, 240, 420):
            for dest in ("Ushant", "Plymouth"):
                r = give(scene("road", ship, wind, aweigh=a), [(f"shape a course for {dest}", 0)], after=3000)
                r["said"] = [(s[0], s[1], s[2], s[3][-420:]) for s in r["said"]]
                r["log"] = [e for e in r["log"] if e[1] != "helm.set"]
                show(f"{ship} wind {wind} +{a} {dest}", r, True)
