# ruff: noqa
"""The same games on two trees: who is ashore where, by what was said. argv: TRUNK.json HERE.json [all]"""
import json, re, sys
a, b = ({x["g"]: x for x in json.load(open(f))} for f in sys.argv[1:3]); both = sorted(set(a) & set(b)); G = lambda x: x["ground"]
def what(s):
    for k, t in (("given another course", "by the wind on the"), ("by the head, water asked", "by the head for it she would"), ("put about by the head", "put about by the head"), ("held, then put about", "until she has, then put about"), ("claws off", "to claw off"), ("waits till she is round", "the tack she is leaving"), ("the course as she comes round", "given her as she comes round"), ("held for her sweeps", "till her sweeps")):
        if t in s: return k
    return "steered, worn or other"
print("both", len(both), "| ashore trunk", sum(G(a[g]) is not None for g in both), "here", sum(G(b[g]) is not None for g in both), "| only on one", sorted(set(a) ^ set(b))); T = {}
for g in both:
    k = what(b[g]["said"] + " ".join(str(x[2]) for x in b[g].get("later", []))); t = T.setdefault(k, [0, 0, 0, 0, 0]); x, y = G(a[g]), G(b[g]); t[0] += 1; t[1] += x is not None; t[2] += y is not None; t[3] += x is not None and y is None; t[4] += x is None and y is not None
for k, t in T.items(): print(f"   {k}: {t[0]} games, ashore trunk {t[1]}, here {t[2]}; saved {t[3]}, LOST {t[4]}")
for g in both:
    x, y = a[g], b[g]
    if G(y) is not None and (G(x) is None or G(x) > G(y) + 300): print("WORSE", g, {k: y.get(k) for k in ("ship", "lat", "lon", "wind", "kn", "side", "dest", "u", "start")}, "trunk", G(x), "here", G(y), y.get("where"), "\n     trunk said:", x["said"][-330:], "\n     here said: ", y["said"][-420:], "\n     later:", [(z[0], z[2][-200:]) for z in y.get("later", [])][:3])
