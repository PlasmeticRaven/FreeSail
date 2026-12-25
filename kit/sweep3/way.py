"""way.py LAT LON 'lat lon' ... : least depth every 5 m on each leg."""
import sys; X=sys.argv[1:]; sys.argv=["x"]; exec(open("/KIT/sweep3/berth.py").read().split("if __name__")[0])
import re; from freesail.world.geo import Position
def pt(w):
    if w in c.features: return c.features[w].position
    m=re.match(r"(\d+) ([\d.]+) ([NS]) (\d+) ([\d.]+) ([EW])$",w)
    if m: a,b,n,e,f,h=m.groups(); return Position((int(a)+float(b)/60)*(1 if n=="N" else -1),(int(e)+float(f)/60)*(1 if h=="E" else -1))
    a,b=w.split(); return Position(float(a),float(b))
ps=[pt(x) for x in X]
for p,q in zip(ps,ps[1:]):
    b,m=bd(p,q); L=[(c.depth_at(dp(p,b,m*i/max(1,int(m/5)))) if c.depth_at(dp(p,b,m*i/max(1,int(m/5)))) is not None else -9,m*i/max(1,int(m/5))) for i in range(int(m/5)+1)]; k=min(L)
    print(f"{m:.0f} m {b:.0f} least {k[0]:.2f} m at {k[1]:.0f}")
