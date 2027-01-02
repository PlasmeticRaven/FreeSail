# ruff: noqa
"""Is what she was told true? argv: TRUNK.json HERE.json. 'By the wind she would be on the shoal in D': on the trunk she WAS kept by the wind, and when did
she touch? 'N miles of water': here she was given it, and when did she touch? And who was ashore within twenty minutes, by what was said."""
import json, re, sys
W = {"half a": .5, "a": 1.0, "2": 2.0, "3": 3.0}; N = {"less than a": .5, "a": 1, "two": 2, "three": 3, "four": 4, "five": 5}
def dist(t):
    m = re.search(r"(less than a|a|two|three|four|five) cables?", t)
    if m: return N[m.group(1)] / 10
    m = re.search(r"(half a|a|\d) miles?", t); return W.get(m.group(1)) if m else 0.0
a, b = ({x["g"]: x for x in json.load(open(f))} for f in sys.argv[1:3]); R = {"early": {}, }

src = open(__file__.replace("true.py", "cmp.py")).read(); exec(src[src.index("def what"):src.index("print(\"both\"")])
E1 = {}
for g in sorted(set(a) & set(b)):
    k = what(b[g]["said"]); e = E1.setdefault(k, [0, 0, 0]); e[0] += 1; e[1] += (a[g]["ground"] or 9e9) < 1200; e[2] += (b[g]["ground"] or 9e9) < 1200
print("ashore within twenty minutes of the order:", {k: f"{v[0]} games, trunk {v[1]}, here {v[2]}" for k, v in E1.items()})
for g in sorted(set(a) & set(b)):
    s = b[g]["said"]; m = re.search(r"by the wind on the \w+ tack she would be on the shoal in (.*?), and she is given (.*?), (.*?) by the chart", s)
    if m: print(f"  {g} {b[g]['ship']} {b[g]['kn']:.0f} kn {b[g].get('start', '')[5:16]}: by the wind shoal in {m.group(1)}: the trunk, kept so, ashore at {a[g]['ground']} | given {m.group(2)}, {m.group(3)[-70:]}: here ashore at {b[g]['ground']}")
    m = re.search(r"by the head for it she would be on the shoal in (.*?), and", s)
    if m: print(f"  {g} by the head shoal in {m.group(1)}; clawed off: trunk {a[g]['ground']} here {b[g]['ground']}")
