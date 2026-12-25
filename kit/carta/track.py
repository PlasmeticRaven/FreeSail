import sys,os,math; root="/home/user/wt-cart"; sys.path.insert(0,root); os.chdir(root); sys.path.insert(0,"/scratch/p147")
from freesail.world.chart import load_chart
from freesail.world.geo import Position as P, bearing_and_distance as bd, off_the_line_m
from cartashore import ll
c=load_chart("atlantic-east"); L=c.features["la-losa"].position; A=c.features["santa-ana-shoal"].position
O=P(37.58,-.984); K=P(37.5881,-.9868)
def dm(p): return "%.3f %.3f"%((p.lat_deg-37)*60,(-p.lon_deg)*60)
for name,ms in {"mid Nav-Laxa":[P(*map(float,ll(2130,2345)))],"a little S":[P(*map(float,ll(2180,2330)))],"two":[P(*map(float,ll(2330,2330))),P(*map(float,ll(2130,2360)))],"two b":[P(*map(float,ll(2380,2350))),P(*map(float,ll(2140,2370)))]}.items():
    pts=[O,*ms,K]; out=[]
    for a,b in zip(pts,pts[1:]):
        n,q=c.least_depth_along(a,b); s=min(c.nearest_shore(a.advanced(*(x*t for x in a.offset_to(b)))).distance_m for t in [i/40 for i in range(41)])
        def off(p):
            dx,dy=a.offset_to(b); x,y=a.offset_to(p); t=min(1,max(0,(x*dx+y*dy)/(dx*dx+dy*dy))); return math.hypot(x-t*dx,y-t*dy)
        out.append("least %.1f m, shore %d m, Laxa %d, Ana %d"%(n,s,off(L),off(A)))
    print(name,[dm(m) for m in ms],out)
