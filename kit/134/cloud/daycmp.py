"""Lay two trees' shipped days side by side (daylog.py's folders): daycmp.py OLD NEW [-v].
For every day: the first hour the player's log parts, the first hour a hull's place parts, the hulls whose end differs,
the groundings and anchorings old and new, and with -v the player's lines that are in one log and not in the other."""
import collections, glob, gzip, json, os, sys
old, new, v = sys.argv[1], sys.argv[2], "-v" in sys.argv
names = sorted(os.path.basename(p)[:-5] for p in glob.glob(f"{new}/*.json"))
moved = same = 0
for n in names:
    if not os.path.exists(f"{old}/{n}.json"):
        print(n, "NOT SAILED on the old"); continue
    a, b = (json.load(open(f"{d}/{n}.json")) for d in (old, new))
    assert a["hours"] == b["hours"], n
    lh = next((i + 1 for i, (x, y) in enumerate(zip(a["by_hour"], b["by_hour"])) if x[:2] != y[:2]), None)
    ph = next((i + 1 for i, (x, y) in enumerate(zip(a["by_hour"], b["by_hour"])) if x[2:] != y[2:]), None)
    hs = [k for k in sorted(set(a["end"]) | set(b["end"])) if a["end"].get(k) != b["end"].get(k)]
    ag = a["aground"] != b["aground"]; an = a["anchored"] != b["anchored"]
    if not (lh or ph or hs or ag or an):
        same += 1; continue
    moved += 1
    print(f"{n}: log parts in hour {lh}, places in hour {ph}, hulls that end otherwise {len(hs)} of {len(b['end'])}; lines {a['by_hour'][-1][0]} -> {b['by_hour'][-1][0]}")
    for w, x, y in (("aground", a["aground"], b["aground"]), ("anchored", a["anchored"], b["anchored"])):
        for k in sorted(set(x) | set(y)):
            if x.get(k) != y.get(k): print(f"   {w} {b['end'].get(k, a['end'].get(k, {})).get('name', k)}: {x.get(k, [])} -> {y.get(k, [])}")
    for k in hs[:12]:
        x, y = a["end"].get(k) or {}, b["end"].get(k) or {}
        if x.get("place") != y.get("place") or x.get("state") != y.get("state"):
            print(f"   {y.get('name') or x.get('name')}: {x.get('place')} {x.get('state')} -> {y.get('place')} {y.get('state')}")
    if v:
        la, lb = (gzip.open(f"{d}/{n}.log.gz", "rt").read().splitlines() for d in (old, new))
        ca, cb = collections.Counter(la), collections.Counter(lb)
        for t, c, d in (("-", ca, cb), ("+", cb, ca)):
            q = sorted((c - d).elements(), key=lambda s: int(s.split(" ", 1)[0]))
            for s in q[:25]: print("     ", t, s[:230])
            if len(q) > 25: print("     ", t, "...", len(q) - 25, "more")
print(f"{len(names)} days: {same} the same to the bit, {moved} moved; aground (hulls) old", sum(len(json.load(open(f'{old}/{n}.json'))['aground']) for n in names if os.path.exists(f'{old}/{n}.json')), "new", sum(len(json.load(open(f'{new}/{n}.json'))['aground']) for n in names))
