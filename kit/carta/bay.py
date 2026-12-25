import sys,os,math,json; root="/home/user/wt-cart"; sys.path.insert(0,root); os.chdir(root); sys.path.insert(0,"/scratch/p147")
from freesail.world.chart import load_chart
from freesail.world.tide import load_tide
from freesail.world.geo import Position as P, bearing_and_distance as bd
from freesail.world import regimes as G
from cartashore import ll
c=load_chart("atlantic-east"); t=load_tide(); L=c.features["la-losa"].position; A=c.features["santa-ana-shoal"].position; O=P(37.58,-.984)
F=[G.figures_of_file("data/ships/%s.yaml"%s) for s in("merchant-brig","frigate-36","seventy-four","three-decker")]
def off(a,b,p):
    dx,dy=a.offset_to(b); x,y=a.offset_to(p); u=min(1,max(0,(x*dx+y*dy)/(dx*dx+dy*dy))); return math.hypot(x-u*dx,y-u*dy)
r=[]
for x in range(1500,2200,50):
    for y in range(1400,2200,50):
        q=P(*map(float,ll(x,y))); d=c.depth_at(q)
        if d is None or d<9: continue
        w=[G.on_her_circle(c,t,q,f)[0] for f in F]; n,_=c.least_depth_along(O,q); r.append((x,y,q,d,w,n,off(O,q,L),off(O,q,A),c.nearest_shore(q).distance_m))
for x,y,q,d,w,n,l,a,s in r:
    if w[-1]>=1.0 and l>230: print("px %d %d  %.5f %.5f  %.1f m (%.1f br)"%(x,y,q.lat_deg,q.lon_deg,d,(d+.2)/1.672),[round(v,1) for v in w],"way least %.1f, Laxa %d, Ana %d, shore %d"%(n,l,a,s))
