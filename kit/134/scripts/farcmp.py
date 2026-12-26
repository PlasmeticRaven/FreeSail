"""Every ship of the shipped days in two trees side by side (far404.py's folders): farcmp.py OLD NEW.
For each day in both: the first hour a ship's place parts, and at the end every ship that lies elsewhere, how far,
with both states; ships in one list and not in the other; and the minutes over dry land (one sample in five minutes)."""
import json, math, os, sys
old, new = sys.argv[1:3]
def nm(a, b): return math.hypot((a[0]-b[0])*60, (a[1]-b[1])*60*math.cos(math.radians(a[0])))
for f in sorted(os.listdir(new)):
    if not f.endswith(".json"): continue
    if not os.path.exists(f"{old}/{f}"): print(f[:-5], "NOT SAILED in", old); continue
    a, b = (json.load(open(f"{d}/{f}")) for d in (old, new))
    first = {}
    for h, (x, y) in enumerate(zip(a["by_hour"], b["by_hour"]), 1):
        for k in set(x[2]) | set(y[2]):
            if x[2].get(k) != y[2].get(k): first.setdefault(k, h)
    ea, eb = ({v["id"]: v for v in j["end"]} for j in (a, b))
    print(f"{f[:-5]}: ships {len(ea)} / {len(eb)}, parted {len(first)}, let go {[(x['tick'], x['set']) for x in a['let']]} / {[(x['tick'], x['set']) for x in b['let']]}")
    for k in sorted(set(ea) | set(eb) | set(first), key=str):
        x, y = ea.get(k), eb.get(k)
        dx, dy = a["dry"].get(k, 0), b["dry"].get(k, 0)
        if k not in first and dx == dy: continue
        n = (y or x or {}).get("name", k)
        s = lambda v: "gone from the sea" if v is None else f"{v['at']} {v['state']}{' done' if v['done'] else ''} {v['goal'][:40]}"
        d = f"{nm(x['at'], y['at']):.1f} nm apart" if x and y else ""
        print(f"   {n} ({k}) from hour {first.get(k)}: {s(x)} -> {s(y)} {d}; dry {dx} -> {dy}")
