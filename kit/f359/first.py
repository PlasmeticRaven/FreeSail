"""344, the lead's question: is the first mark of the way out one a ship at her berth must go to? The straight line from the berth to the second mark, beside the way by the first."""
import sys,os,re,yaml; root="/home/user/wt-h2"; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail.world.geo import bearing_and_distance as bd, destination as dp
from freesail.core.world import Position
c=load_chart("atlantic-east")
def pos(x):
    if x in c.features: return c.features[x].position
    m=re.fullmatch(r"(\d+) ([\d.]+) N (\d+) ([\d.]+) ([EW])",x); return Position(int(m[1])+float(m[2])/60,(1 if m[5]=="E" else -1)*(int(m[3])+float(m[4])/60))
def least(a,b,side=0):
    B,D=bd(a,b); m=(99,0)
    for k in range(0,int(D),20):
        p=dp(a,B,k); p=dp(p,(B+90)%360,side) if side else p; d=c.depth_at(p); d=99 if d is None else d
        if d<m[0]: m=(d,k)
    return m
for port in sys.argv[1:]:
    d=yaml.safe_load(open(f"data/ports/{port}.yaml",encoding="utf-8")); t=d["tracks"]["to_sea"]; a=c.features[d["anchorage"]["feature"]].position
    M=[pos(x) for x in t]; b1,d1=bd(a,M[0]); 
    print(f"== {port}: berth {a.lat_deg:.4f} {a.lon_deg:.4f}; marks {t}")
    print(f"  berth to the first: {b1:.0f} deg, {d1/1852:.2f} nm, least {least(a,M[0])[0]:.1f} m")
    if len(M)>1:
        b2,d2=bd(a,M[1]); b12,d12=bd(M[0],M[1]); l=least(a,M[1])
        print(f"  first to second: {b12:.0f} deg, {d12/1852:.2f} nm, least {least(M[0],M[1])[0]:.1f} m; turn there {((b12-b1+180)%360)-180:.0f} deg")
        print(f"  berth straight to the second: {b2:.0f} deg, {d2/1852:.2f} nm, least {l[0]:.1f} m at {l[1]/1852:.2f} nm; a cable each side {least(a,M[1],185)[0]:.1f}, {least(a,M[1],-185)[0]:.1f}")
        if len(M)>2:
            l=least(a,M[2]); print(f"  berth straight to the third: {bd(a,M[2])[0]:.0f} deg {bd(a,M[2])[1]/1852:.2f} nm least {l[0]:.1f} at {l[1]/1852:.2f}")
if "hyeres" in sys.argv[1:]:
    a=c.features["hyeres-road"].position; t=pos("43 00.00 N 6 18.60 E"); print("hyeres to the third, a cable each side",least(a,t,185),least(a,t,-185))
    # the schooner a mile seaward of Falmouth's ruled mark, bound for Brest's outer road
    m=Position(50.1424,-5.0250); s=dp(m,160,1852); u=Position(48.45,-5.3); print("falmouth: a mile seaward of the mark, SSW for Ushant",least(s,u),least(s,u,185),least(s,u,-185))
