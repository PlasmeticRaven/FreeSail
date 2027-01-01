"""A course shaped for Ushant as she weighs in Carrick Road: alone, and after one or two steers."""
import sys

from play import give, scene, show

T = [[("shape a course for Ushant", 0)],
     [("steer W by N", 30), ("shape a course for Ushant", 0)],
     [("steer SE by S", 45), ("steer W by N", 30), ("shape a course for Ushant", 0)],
     [("steer SE by S", 45), ("steer W by N", 30), ("steer S", 0)]]
for a in (0, 120, 240, 420):
    for o in T:
        w = scene("road", aweigh=a)
        r = give(w, o)
        r["log"] = [e for e in r["log"] if e[1] != "helm.set"]
        r["said"] = [(s[0], s[1], s[2], s[3][-330:]) for s in r["said"]]
        show(f"{a} {[x[0] for x in o]}", r, "-v" in sys.argv)
