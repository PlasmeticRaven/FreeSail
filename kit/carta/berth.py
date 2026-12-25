import sys,os,glob,math; root="/home/user/wt-cart"; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail.world.tide import load_tide
from freesail.world.geo import Position as P, bearing_and_distance as bd
from freesail.world import regimes as G
c=load_chart("atlantic-east"); t=load_tide() if not load_tide.__code__.co_argcount else load_tide()
F={os.path.basename(f)[:-5]:G.figures_of_file(f) for f in ["data/ships/%s.yaml"%s for s in("smack","merchant-brig","frigate-36","seventy-four","three-decker")] for f in [f]}
print({k:(round(v.draught_m,2),round(v.length_m)) for k,v in F.items()}, "tide",G.tide_span(t,P(37.588,-.985)))
L=c.features["la-losa"].position
best=[]
for i in range(-10,16):
    for j in range(-10,14):
        q=P(37.5890+i*0.00015,-0.9862+j*0.0002)
        d=c.depth_at(q)
        if d is None or d<7: continue
        w=[G.on_her_circle(c,t,q,f)[0] for f in F.values()]
        sh=c.nearest_shore(q); off=bd(q,L)[1]
        best.append((min(w[-2:]),q,d,w,off,sh))
best.sort(key=lambda x:-x[0])
for b in best[:12]: print("%.5f %.5f depth %.1f under keel"%(b[1].lat_deg,b[1].lon_deg,b[2]),[round(x,1) for x in b[3]],"Laxa %d m"%b[4], b[5][0] if isinstance(b[5],tuple) else b[5])
for q in (P(37.591,-.9852),): print("the old mark",c.depth_at(q),[round(G.on_her_circle(c,t,q,f)[0],1) for f in F.values()])
