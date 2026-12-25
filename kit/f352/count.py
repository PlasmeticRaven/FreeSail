"""Carried fault 352: the 26 ports whose anchorage has less than 3.6 m within 60 m: what stands there. python3 count.py ROOT"""
import sys,os,math,yaml,json
root=sys.argv[1]; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail.world.geo import bearing_and_distance as bd, destination as dp
from freesail.core.world import Position
P="arrecife bougie boulogne cabras ceuta civita-vecchia dartmouth djidjelli genoa lampedusa le-havre lipari lisbon marsaxlokk milazzo oporto paimboeuf palermo palma poole rosas santa-cruz-de-la-palma santander scilla ustica villefranche".split()
charts={r:load_chart(r) for r in ("atlantic-east",)}
def ring(c,p,r0,r1,step):
    out=[]
    r=r0
    while r<=r1:
        n=max(1,int(2*math.pi*r/step))
        for k in range(n):
            b=360*k/n; q=dp(p,b,r) if r else p; d=c.depth_at(q); out.append((99 if d is None else d,b,r,q))
        r+=step
    return out
CARD="N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split()
for port in P:
    d=yaml.safe_load(open(f"data/ports/{port}.yaml",encoding="utf-8")); a=d["anchorage"]; c=charts["atlantic-east"]
    p=Position(a["lat_deg"],a["lon_deg"]) if "lat_deg" in a else c.features[a["feature"]].position
    lv=c.level_at(p); at=c.depth_at(p); R=ring(c,p,0,60,10); lo=min(R,key=lambda x:x[0]); bad=[x for x in R if x[0]<3.6]
    # the nearest place where a circle of 100 m holds 5 m at the datum
    best=None
    for r in range(0,1500,25):
        for k in range(max(1,int(2*math.pi*r/50))):
            b=360*k/max(1,int(2*math.pi*r/50)); q=dp(p,b,r) if r else p
            dq=c.depth_at(q)
            if dq is None or dq<5: continue
            m=min(x[0] for x in ring(c,q,20,100,20))
            if m>=5: best=(r,b,dq,m,q); break
        if best: break
    ddf={k:(d.get(k) or {}).get("depth_fathoms") for k in ("anchorage","mooring","outer_road")}; dd={k:(d.get(k) or {}).get("deep_draught_ft") for k in ("anchorage","mooring")}
    print(f"{port:24s} level {lv} at {at if at is None else round(at,1)} m; least within 60 m {lo[0]:.1f} at {CARD[int(lo[1]/22.5+.5)%16]} {lo[2]}; {100*len(bad)//len(R)}% under 3.6; file {ddf} {dd};", f"nearest 5 m circle {best[0]} m {CARD[int(best[1]/22.5+.5)%16]}, {best[2]:.0f} m there, {best[3]:.0f} least, {best[4].lat_deg:.5f} {best[4].lon_deg:.5f}, level {c.level_at(best[4])}" if best else "no 5 m circle within 1500 m",flush=True)
