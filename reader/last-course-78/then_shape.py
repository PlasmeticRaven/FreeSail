"""Weighed in Carrick Road with a fair wind, steered for the channel, then a course shaped while the
wear for it waits: does she keep the wear, lose both, and where does she end? argv: wind [-v]"""
import sys

from play import give, scene, show

wind = float(sys.argv[1])
for dest in ("Ushant", "Plymouth"):
    for first in ("steer SE by S", "steer SSE", "steer S by E"):
        for a in (150, 240):
            for gap in (30, 90):
                w = scene("road", wind=wind, aweigh=a)
                r = give(w, [(first, gap), (f"shape a course for {dest}", 0)], after=3000)
                r["said"] = [(s[0], s[1], s[2], s[3][-420:]) for s in r["said"]]
                r["log"] = [e for e in r["log"] if e[1] != "helm.set"]
                show(f"wind {wind:.0f} aweigh+{a} {first}, {gap} s, {dest}", r, "-v" in sys.argv)
