"""Every mark that states a ground (bottom, anchorage, road) at a commit, as its region's index gives it: old beside new,
and where the lead would bring up other words. python3 grounds.py ROOT OLD NEW"""
import sys, subprocess, json, yaml, math
root, old, new = sys.argv[1:4]
KINDS = {"bottom", "anchorage", "road"}
def show(ref, p): return subprocess.run(["git", "-C", root, "show", f"{ref}:{p}"], capture_output=True, check=True).stdout
def marks(ref):
    m = yaml.load(show(ref, "data/charts/manifest.yaml"), Loader=yaml.CSafeLoader); out = {}
    for r, e in m["regions"].items():
        if not e.get("features"): continue
        idx = json.dumps(json.loads(show(ref, "data/charts/" + e["index"])))
        for f in yaml.load(show(ref, "data/charts/" + e["features"]), Loader=yaml.CSafeLoader)["features"]:
            if f["kind"] in KINDS and f.get("bottom"):
                out[f["id"]] = (round(f["lat_deg"], 5), round(f["lon_deg"], 5), f["bottom"], f'"{f["id"]}"' in idx, r)
    return out
a, b = marks(old), marks(new)
print(old, len(a), "marks state a ground;", new, len(b), "; out of their index:", [k for k, v in a.items() if not v[3]], [k for k, v in b.items() if not v[3]])
ch = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
for k in ch: print("  ", k, "\n      old", a.get(k), "\n      new", b.get(k))
def words(ms, la, lo):
    best = (3.0, "")
    for v in ms.values():
        if not v[3] or abs(v[0] - la) > .06: continue
        d = math.hypot((v[0] - la) * 60, (v[1] - lo) * 60 * math.cos(math.radians(la)))
        if d < best[0]: best = (d, v[2])
    return best[1]
for k in ch:
    c = b.get(k) or a[k]; n = dif = 0; pairs = {}
    for i in range(-40, 41):
        for j in range(-40, 41):
            la = c[0] + i * .1 / 60; lo = c[1] + j * .1 / 60 / math.cos(math.radians(c[0])); n += 1
            x, y = words(a, la, lo), words(b, la, lo)
            if x != y: dif += 1; pairs[(x, y)] = pairs.get((x, y), 0) + 1
    print("  about", k, ":", dif, "of", n, "places a cable apart change;", pairs)
