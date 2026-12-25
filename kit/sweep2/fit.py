"""Where a pilot's words put a road. fit(port, depth fm (lo,hi), refs [(id or (lat,lon), bearing OF THE REF from the berth true lo, hi, dist m lo, hi)], shore m (lo,hi)):
the places within reach that keep every one, and of them those with a frigate's whole circle; the nearest to the mark, and the count."""
import sys; sys.argv=["x"]; exec(open("/tmp/claude-0/s/090418368502/scratchpad/p147/f352/berth.py").read().split("if __name__")[0])
from freesail.world import regimes; from freesail.world.tide import load_tide; from freesail.world.geo import Position; from freesail.world.ports import load_port,port_files
T=load_tide(); FIG={h:regimes.figures_of_file(f"data/ships/{h}.yaml") for h in ("merchant-brig","frigate-36","seventy-four")}
def ref(r): return c.features[r].position if isinstance(r,str) else Position(*r)
def inarc(b,lo,hi): return hi-lo>=360 or (b-lo)%360<=(hi-lo)%360
def fit(port,depth,refs=(),shore=None,reach=2500,step=40,say=5,apart=200,ship="frigate-36",test=None):
    m=load_port(port_files()[port],c).anchorage.position; d0=c.depth_at(m)/FM
    print(f"== {port}: now {m.lat_deg:.4f} {m.lon_deg:.4f} {d0:.1f} fm; wants {depth[0]:.1f}-{depth[1]:.1f}")
    for r,b0,b1,m0,m1 in refs:
        b,d=bd(m,ref(r)); print(f"     {r}: bears {b:.0f} at {d:.0f} m from the mark; the pilot {b0}-{b1}, {m0}-{m1} m", "" if inarc(b,b0,b1) and m0<=d<=m1 else "  APART")
    n=0; keep=0; got=[]; best=None
    for r in range(0,reach,step):
        k=max(1,int(2*math.pi*r/step))
        for i in range(k):
            q=dp(m,360*i/k,r) if r else m; ok=True
            for f,b0,b1,m0,m1 in refs:
                b,d=bd(q,ref(f))
                if not(inarc(b,b0,b1) and m0<=d<=m1): ok=False; break
            if not ok or (test and not test(q)): continue
            if shore:
                s=(c.coast_distance(q) or (9e9,))[0]
                if not shore[0]<=s<=shore[1]: continue
            keep+=1; d=c.depth_at(q); d=99 if d is None else d
            if best is None or abs(d/FM-sum(depth)/2)<abs(best[0]-sum(depth)/2): best=(d/FM,q,r,360*i/k)
            if not depth[0]*FM<=d<=depth[1]*FM: continue
            n+=1
            if len(got)<say and all(bd(q,g)[1]>apart for g in got) and regimes.floats_on_her_circle(c,T,q,FIG[ship]): got.append(q); show(q,f"{r} m {P(360*i/k)}"+"".join(f" [{f} {bd(q,ref(f))[0]:.0f} at {bd(q,ref(f))[1]:.0f}]" for f,*_ in refs))
    print(f"     places by the words {keep}, with the depth too {n}"+(f"; nearest in depth {best[0]:.1f} fm at {best[1].lat_deg:.4f} {best[1].lon_deg:.4f}, {best[2]} m {P(best[3])}" if best else ""))
    return got

def opened(near,far,lo,hi):
    """The far mark open of the near one by lo to hi degrees to the right (clockwise) of it, seen from the berth."""
    def t(q):
        a,b=bd(q,ref(near))[0],bd(q,ref(far))[0]; o=(b-a+180)%360-180
        return lo<=o<=hi
    return t
