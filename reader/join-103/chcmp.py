# ruff: noqa
"""chase.py's games side by side. argv: the trunk, the join without the captain's lines, the join"""
import json, sys
X = [{i["g"]: i for i in json.load(open(f))} for f in sys.argv[1:4]]; G = sorted(set(X[1]) & set(X[2])); same = 0
def s(i): return None if i is None else dict(aground=i["aground"][:1] and i["aground"][0][0], spans=i["spans"], hid=i["hid"], states=i["states"], end=i["end"], nm=round(i["dist"] / 1852, 1), struck=i["struck"])
def fam(i): return (i["states"], i["spans"], i["dist"], i["aground"])
for g in G:
    a, b, c = (x.get(g) for x in X)
    if fam(b) == fam(c): same += 1; continue
    print(f"## {g} wind {c['wind']} {c['kn']} turns {c['turns']} east {c['east']}"); print("   trunk  ", s(a)); print("   without", s(b)); print("   here   ", s(c))
for n, x in zip(("trunk", "without", "here"), X):
    y = [x[g] for g in G if g in x]; print(n, len(y), "aground", sum(bool(i["aground"]) for i in y), "chasing+engaging min", sum(v for i in y for k, v in i["states"].items() if k in ("chasing", "engaging", "action", "in action")), "ends", {k: sum(i["end"] == k for i in y) for k in {i["end"] for i in y}}, "struck", sum(bool(i["struck"]) for i in y), "stood off min", sum(min(e, 135) - o for i in y for o, e in i["spans"]))
print("same with the lines and without:", same, "of", len(G))
