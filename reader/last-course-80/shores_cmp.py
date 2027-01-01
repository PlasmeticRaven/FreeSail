# ruff: noqa
"""The same games of shores.py on two trees: who is ashore where. argv: TRUNK.json HERE.json [all]"""
import json
import sys

a, b = ({x["g"]: x for x in json.load(open(f))} for f in sys.argv[1:3])
both = sorted(set(a) & set(b))
print("both", len(both), "only trunk kept", len(set(a) - set(b)), "only here", len(set(b) - set(a)))
given = [g for g in both if "she is given" in b[g]["said"]]
print("given a course instead:", len(given), "ashore trunk/here",
      sum(a[g]["ground"] is not None for g in given), sum(b[g]["ground"] is not None for g in given))
for g in both:
    x, y = a[g], b[g]
    if y["ground"] is not None and (x["ground"] is None or x["ground"] > y["ground"] + 120):
        print("WORSE HERE", g, {k: y[k] for k in ("ship", "lat", "lon", "wind", "kn", "side", "dest", "u")},
              "trunk", x["ground"], x["head"], "here", y["ground"], y["head"], "\n    ", y["said"][-330:])
    elif "she is given" in y["said"] and "all" in sys.argv:
        print("given", g, y["ship"], y["wind"], y["kn"], "trunk", x["ground"], "here", y["ground"], "|",
              y["said"][y["said"].index("she is given"):][:140])
