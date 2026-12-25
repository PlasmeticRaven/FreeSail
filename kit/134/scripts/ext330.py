"""The chart's dangers: how many carry an extent, a head, and what each kind has. No World."""
import glob, yaml, collections, statistics as st
K={"rock","ledge","drying"}; c=collections.Counter(); rows=[]; seen={}
for p in sorted(glob.glob("data/charts/features/*.yaml")):
    d=yaml.safe_load(open(p)) or {}
    for f in (d.get("features") or d if isinstance(d,dict) else d):
        if not isinstance(f,dict): continue
        k=f.get("kind"); isl = k=="island" and f.get("grid_lacks")
        if k in K or isl: rows.append((p.split("/")[-1][:-5],f))
print(len(rows),"dangers the keel can strike")
for k in ("rock","ledge","drying","island"):
    r=[f for _,f in rows if f["kind"]==k]; e=[float(f["extent_m"]) for f in r if f.get("extent_m")]
    print(k,len(r),"with an extent",len(e),"under a cable",sum(x<185.2 for x in e),"median",st.median(e) if e else None,"no dries_m",sum(f.get("dries_m") is None for f in r))
print("keys",collections.Counter(k for _,f in rows for k in f).most_common(30))
print([ (p,f.get("id"),f.get("extent_m")) for p,f in rows if f.get("extent_m") and float(f["extent_m"])<185.2][:40])
