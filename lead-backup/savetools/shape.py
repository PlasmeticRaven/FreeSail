# Reads a save AS DATA (json only) and prints its shape. Run with python -I. Reads and prints only.
import json, sys
p = sys.argv[1]
with open(p, encoding="utf-8") as f:
    d = json.load(f)
def shape(v, depth=0, key=""):
    pad = "  " * depth
    if isinstance(v, dict):
        print(f"{pad}{key}: dict[{len(v)}] keys={list(v)[:14]}")
        if depth < 2:
            for k, x in list(v.items())[:40]:
                shape(x, depth + 1, k)
    elif isinstance(v, list):
        kinds = {}
        for x in v[:2000]:
            kinds[type(x).__name__] = kinds.get(type(x).__name__, 0) + 1
        print(f"{pad}{key}: list[{len(v)}] of {kinds}")
        if v and depth < 2:
            shape(v[0], depth + 1, key + "[0]")
            shape(v[-1], depth + 1, key + "[-1]")
    else:
        s = repr(v)
        print(f"{pad}{key}: {type(v).__name__} {s[:160]}")
shape(d)
