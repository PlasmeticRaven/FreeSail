"""352: for each mark too near the shore, the nearest places with the pilot's depth and a clear swing."""
import sys,os,math; root="/home/user/wt-h2"; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail.world.geo import bearing_and_distance as bd, destination as dp
c=load_chart("atlantic-east"); FM=1.8288
# feature: (least, most) by its source's words, in fathoms (a braza 0.9 of one, a brasse 0.89)
W={"puerto-de-naos":(3,7),"bougie-road":(5.5,7.3),"boulogne-road":(4,6.5),"porto-de-cabras":(5,8),"ceuta-road":(7.3,12.8),"djidjelli-anchorage":(8.9,10.7),"lampedusa-harbour":(5,6),"lipari-anchorage":(12,14),"belem-road":(13.7,16.4),"marsaxlokk":(5,15),"milazzo-road":(22,28),"rosas-road":(7.3,9),"santa-cruz-de-la-palma-road":(15,20),"scilla-anchorage":(9,15),"santa-maria-ustica":(4,8),"villefranche-road":(8,18),"lorient-x":None}
CARD="N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split()
def ringmin(p,R):
    m=99.0; r=20
    while r<=R:
        n=max(8,int(2*math.pi*r/20))
        for k in range(n):
            d=c.depth_at(dp(p,360*k/n,r)); d=99 if d is None else d
            if d<m: m=d
            if m<0: return m
        r+=20
    return m
for fid,w in W.items():
    if fid not in c.features or not w: continue
    p=c.features[fid].position; print(f"== {fid}: now {p.lat_deg:.4f} {p.lon_deg:.4f}, {c.depth_at(p)/FM:.1f} fm, least within 100 {ringmin(p,100):.1f} m, 150 {ringmin(p,150):.1f} m; the source {w[0]}-{w[1]} fm",flush=True)
    for R in (100,150):
        got=[]
        for r in range(0,1300,20):
            n=max(1,int(2*math.pi*r/30))
            for k in range(n):
                q=dp(p,360*k/n,r) if r else p; d=c.depth_at(q)
                if d is None or not (w[0]*FM-.5<=d<=w[1]*FM+.5): continue
                m=ringmin(q,R)
                if m>=6.0: got.append((r,360*k/n,d,m,q)); break
            if got: break
        for r,b,d,m,q in got: print(f"   swing {R}: {r} m {CARD[int(b/22.5+.5)%16]}: {q.lat_deg:.4f} {q.lon_deg:.4f}, {d/FM:.1f} fm, least {m:.1f} m",flush=True)
        if not got: print(f"   swing {R}: none within 1300 m",flush=True)
