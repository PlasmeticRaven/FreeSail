"""Two trees' 42 captains side by side: cmp42.py OLD NEW"""
import re, sys
def rd(p):
    d = {}
    for l in open(p):
        m = re.match(r"## \S+ in (\S+) \S+ w(\d+) h(\d+) \| (.*?) \| anchored (\w+) \| (.*?) \| least under her \((.*?)\) \|.*\| (.*)$", l.strip())
        if m: d[(m[1], int(m[2]), int(m[3]))] = (m[4], m[5], m[6], m[7], m[8])
    return d
a, b = rd(sys.argv[1]), rd(sys.argv[2])
g = lambda x: x[0].startswith("AGROUND")
print(len(a), len(b), "aground old", sum(map(g, a.values())), "new", sum(map(g, b.values())), "| without Lisbon", sum(g(v) for k, v in a.items() if k[0] != "lisbon"), sum(g(v) for k, v in b.items() if k[0] != "lisbon"))
for k in sorted(set(a) | set(b)):
    x, y = a.get(k), b.get(k)
    if x != y: print(k, "\n   old", x, "\n   new", y)
