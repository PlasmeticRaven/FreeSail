# ruff: noqa
"""gull.py's outputs side by side. argv: the trunk's, the join's, the successor's"""
import re, sys
def rd(f):
    d = {}
    for l in open(f):
        if l[:2] != "##": continue
        h, t = l.split("| ", 1); h = " ".join(h.split()[1:]).split(" set [")[0]; m = re.search(r"given (\S.*?\(\d+°\))", t); d[h] = ((m.group(1) if m else "-"), "GYBE" if "gybes" in t else "worn" if "worn round" in t else "about" if "put about" in t else "claw" if "claw off" in t else "", t.rsplit("ashore ", 1)[1].strip())
    return d
a, b, c = map(rd, sys.argv[1:4])
for k in b: print(k, "| TRUNK", a.get(k, ("", "", ""))[1:], "| JOIN", b[k], "| NOW", c.get(k))
