"""352: places for a road's mark. python3 berth.py ID [reach_m] : those nearest the mark now that have, within half a fathom,
the figure or the source's range, a swing of 150 m (and 100) in 6 m at the datum, and no danger within two cables; each with the
bearing and distance from the marks near it."""
import sys,os,math; root="/home/user/wt-352"; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart, HAZARD_KINDS
from freesail.world.geo import bearing_and_distance as bd, destination as dp
c=load_chart("atlantic-east"); FM=1.8288
CARD="N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split()
P=lambda b: CARD[int((b%360)/22.5+.5)%16]
def ring(p,R,stop=-9):
    m=99.0; r=20
    while r<=R:
        n=max(8,int(2*math.pi*r/20))
        for k in range(n):
            d=c.depth_at(dp(p,360*k/n,r)); d=99 if d is None else d
            m=min(m,d)
            if m<stop: return m
        r+=20
    return m
def about(p,R=3000,kinds=None,n=6):
    out=[]
    for f in c.features.values():
        if abs(f.lat_deg-p.lat_deg)>.05 or abs(f.lon_deg-p.lon_deg)>.07: continue
        b,d=bd(p,f.position)
        if d<R and (kinds is None or f.kind in kinds): out.append((d,b,f))
    return sorted(out,key=lambda x:x[0])[:n]
def show(p,tag):
    d=c.depth_at(p); print(f"  {tag}: {p.lat_deg:.5f} {p.lon_deg:.5f}  {d:.1f} m = {d/FM:.1f} fm; least 100 m {ring(p,100):.1f}, 150 m {ring(p,150):.1f}, 200 m {ring(p,200):.1f}; shore {(c.coast_distance(p) or (9e9,0))[0]:.0f} m; dangers "+", ".join(f"{f.id} {x:.0f} m {P(b)}" for x,b,f in about(p,1500,HAZARD_KINDS,3)))
def cands(fid,lo,hi,R=150,least=None,reach=1500,want=4,apart=150):
    least=least or (8.0 if lo>=7.4 else 6.0); p=c.features[fid].position; got=[]
    for r in range(0,reach,20):
        n=max(1,int(2*math.pi*r/25))
        for k in range(n):
            q=dp(p,360*k/n,r) if r else p; d=c.depth_at(q)
            if d is None or not lo*FM<=d<=hi*FM or any(bd(q,g)[1]<apart for g in got): continue
            if ring(q,R,least)<least: continue
            got.append(q); show(q,f"{r} m {P(360*k/n)}")
            if len(got)>=want: return got
    return got
if __name__=="__main__":
    fid,lo,hi=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); R=int(sys.argv[4]) if len(sys.argv)>4 else 150
    f=c.features[fid]; print("==",fid,f.name,"figure",f.depth_fathoms,"wanted",lo,hi,"swing",R); show(f.position,"now")
    for d,b,g in about(f.position,2500,None,9): print(f"     {g.id} ({g.kind}) {d:.0f} m {P(b)} {b:.0f}")
    cands(fid,lo,hi,R)
