"""Carried fault 359: where a captain's own 'the anchorage' order would first let go on the way in.
python3 short.py ROOT [PORT...]: the first place on the port's way in, within 1.8 miles of the anchorage, with less water than its figure (the file's depth and two fathoms, or the rule's own) at low water, half tide and high water of springs."""
import sys,os,math,yaml,glob,re
root=sys.argv[1]; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail.world.tide import load_tide
from freesail.world.geo import bearing_and_distance as bd, destination as dp
from freesail.core.world import Position
from freesail.world import captains
A=float(captains.ANCHORAGE_FATHOMS); F=1.8288; c=load_chart("atlantic-east"); T=load_tide()
def pos(x):
    if x in c.features: return c.features[x].position
    m=re.fullmatch(r"(\d+)(?: ([\d.]+))? ([NS]) (\d+)(?: ([\d.]+))? ([EW])",x.strip()); 
    la=int(m[1])+float(m[2] or 0)/60; lo=int(m[4])+float(m[5] or 0)/60
    return Position(la if m[3]=="N" else -la, lo if m[6]=="E" else -lo)
rows=[]
for p in sorted(glob.glob("data/ports/*.yaml")):
    n=os.path.basename(p)[:-5]
    if sys.argv[2:] and n not in sys.argv[2:]: continue
    d=yaml.safe_load(open(p,encoding="utf-8")); a=d.get("anchorage") or {}; t=d.get("track") or d.get("tracks") or {}
    if not t.get("from_sea"): continue
    try: anc=c.features[a["feature"]].position if a.get("feature") in c.features else Position(a["lat_deg"],a["lon_deg"])
    except Exception as e: print(n,"no anchorage",e); continue
    way=[pos(x) for x in list(t["from_sea"])+list(t.get("in") or [])]+[anc]
    k=T.constants_at(anc)[:2]; mean=float(k[0]); sp=float(k[1]["M2"][0])+float(k[1]["S2"][0])
    from freesail.world.ports import load_port
    from pathlib import Path
    dm=load_port(Path(p),c).anchorage.depth_m; fm=round(dm/F,1) if dm else None; X=float(f"{dm/F+2:.0f}") if dm else A
    pts=[]
    for u,v in zip(way,way[1:]):
        b,L=bd(u,v); m=max(1,int(L/20))
        for i in range(m): pts.append(dp(u,b,L*i/m))
    pts.append(anc); out=[]
    for nm,lv in (("low",mean-sp),("half",mean),("high",mean+sp)):
        s=None
        for q in pts:
            r=bd(q,anc)[1]
            if r>1.8*1852: continue
            dq=c.depth_at(q)
            if dq is not None and dq+lv<X*F: s=(round(r),round(dq,1)); break
        out.append(s)
    here=c.depth_at(anc); rows.append((n,fm,X,round((here or 0)/F,1),out))
for n,fm,X,h,o in rows: print(f"{n:28s} file {fm} fm, the order's figure {X:g}; at the mark {h} fm at the datum; first under it, metres from the anchorage: low {o[0]} half {o[1]} high {o[2]}")
