"""Every port's tracks, leg by leg: which dangers lie within today's reach of the line with less water over the head at low
water (the datum) than a hull draws, and which of them would no longer: A (sized at its size), B (and unsized at half a cable)."""
import math, glob, yaml, sys, os, collections, types
sys.path[:0]=[os.getcwd()]
from freesail import units
from freesail.world.chart import load_chart
from tests.test_chart import WHOLE
from freesail.world.geo import Position
from freesail.world import captains as K
ch = load_chart(WHOLE)
w = types.SimpleNamespace(chart=ch)
scen = collections.defaultdict(set)
for p in glob.glob("data/scenarios/*.yaml"):
    d = yaml.safe_load(open(p)) or {}; s = d.get("scenario") or d
    def walk(x, k=None):
        if isinstance(x, dict):
            for a, b in x.items(): walk(b, a)
        elif isinstance(x, list):
            for b in x: walk(b, k)
        elif k == "ports": scen[str(x)].add(os.path.basename(p)[:-5])
    walk(d)
rows = []
for p in sorted(glob.glob("data/ports/*.yaml")):
    d = yaml.safe_load(open(p)); pid = d.get("id") or os.path.basename(p)[:-5]
    tr = d.get("tracks") or {}
    def place(k):
        r = d.get(k) or {}
        m = K._mark(w, str(r["feature"])) if r.get("feature") else None
        if m is None and "lat_deg" in r: m = (k, Position(r["lat_deg"], r["lon_deg"]))
        return m
    ends = {"in": ("outer_road", "anchorage"), "to_sea": ("anchorage", None), "from_sea": (None, "outer_road")}
    for which in sorted(set(tr) | {"in", "to_sea", "from_sea"}):
        marks = tr.get(which) or []
        ms = [K._mark(w, str(m)) for m in marks]
        a0, z0 = (place(k) if k else None for k in ends.get(which, (None, None)))
        near = lambda p, q: p[1].offset_to(q[1])
        if a0 and (not ms or math.hypot(*near(a0, ms[0])) > 1): ms = [a0, *ms]
        if z0 and ms and math.hypot(*near(ms[-1], z0)) > 1: ms = [*ms, z0]
        if any(m is None for m in ms): print("no mark", pid, which); ms = [m for m in ms if m]
        for a, b in zip(ms, ms[1:]):
            for f, off, crosses in ch.line_passes(a[1], b[1], 0.0):
                if not crosses: continue
                head = f.head_above_datum_m()
                if head is None: continue
                ext = float(f.extent_m); A = ext if ext > 0 else units.CABLE; B = ext if ext > 0 else units.CABLE/2
                rows.append((pid, which, f.name, f.kind, round(off), ext, round(-head,1), off > A, off > B))

C=units.CABLE
R={"today":lambda e:max(e,C),"size":lambda e:e or C,"a quarter more":lambda e:max(e,min(1.25*e,C)) if e else C,"+25":lambda e:max(e,min(e+25,C)) if e else C}
for dr,b in ((2.6,5.8),(5.5,14.2)):
    best={}
    for x in rows:
        if x[6]<dr and ((x[0],x[2]) not in best or x[4]<best[(x[0],x[2])][4]): best[(x[0],x[2])]=x
    print("draught",dr)
    for k,x in best.items(): print("  ",x[0],x[1],"|",x[2],"off",x[4],"size",x[5],"|",{n:("strikes" if x[4]-b/2<=r(x[5]) else "clear by %.0f"%(x[4]-b/2-r(x[5]))) for n,r in R.items()})
    print("   closes by rule:",{n:sum(x[4]-b/2<=r(x[5]) for x in best.values()) for n,r in R.items()})
K={"rock","ledge","drying"}; sz=[]
for p in sorted(glob.glob("data/charts/features/*.yaml")):
    for f in (yaml.safe_load(open(p)) or {}).get("features") or []:
        if f.get("kind") in K or (f.get("kind")=="island" and f.get("grid_lacks")):
            if f.get("extent_m") and float(f["extent_m"])<C: sz.append((float(f["extent_m"]),f["id"],f["kind"]))
print(len(sz),"sizes under a cable:",sorted(collections.Counter(a for a,_,_ in sz).items()))
