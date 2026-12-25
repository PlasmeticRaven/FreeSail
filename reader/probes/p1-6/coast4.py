import sys,numpy as np,json,base64
sys.path[:0]=[".","tests"]
from freesail.api import viewer_coast as V
from freesail.world.chart import load_chart
from freesail.world.geo import Position,destination,bearing_and_distance
from freesail.world.regimes import tide_span
from freesail.world.tide import load_tide
import random
# (1) hypot against the square root, to the byte
rng=random.Random(5); same=n=0; ulp=0
real=V._far
for reg,pts in (("channel-west",[(48.72,-4.0),(50.14,-5.03),(50.33,-4.15),(48.36,-4.5),(49.92,-6.3),(49.97,-5.2)]),("mediterranean-west",[(37.56,-0.97),(37.6,-0.7)])):
    ch=load_chart(reg)
    for i in range(140 if reg[0]=="c" else 40):
        la,lo=rng.choice(pts); la+=rng.uniform(-.06,.06); lo+=rng.uniform(-.08,.08); g=V.Ground(round(la/.05)*.05,rng.uniform(0,400),rng.uniform(0,400)); a=(ch,la,lo,rng.uniform(0,9),rng.uniform(2000,24000),0,g,rng.uniform(8,40))
        V._far=real; x=json.dumps(V.coast_from(*a)); V._far=np.hypot; y=json.dumps(V.coast_from(*a)); n+=1; same+=x==y
V._far=real
a=np.random.default_rng(1).uniform(-24000,24000,(2,2000000)); d=real(*a)-np.hypot(*a); print("coast served by the square root and by hypot, byte for byte:",same,"of",n,"; the two differ in the last place at %.1f%% of points, by at most %.1e m"%(100*(d!=0).mean(),abs(d).max()))
# (2) the missed cells
ch=load_chart("channel-west"); layer=V._layer(ch,"2"); lv=V._level_of(ch,layer.step_sec); B=V.BLOCK; miss=[]; bank=[]
hi={}
for b in layer.boxes:
    r0=int((b["south"]+90)*3600/layer.step_sec)//B; r1=int((b["north"]+90)*3600/layer.step_sec)//B; c0=int((b["west"]+180)*3600/layer.step_sec)//B; c1=int((b["east"]+180)*3600/layer.step_sec)//B
    for r in range(r0,r1+1):
        for c in range(c0,c1+1):
            if (r,c) in hi: continue
            hi[(r,c)]=1; w=(r*B,r*B+B,c*B,c*B+B)
            try: h=np.asarray(layer.window(*w),dtype=np.float32)
            except Exception as e: continue
            if not np.isfinite(h).any(): continue
            la=V._land_of_the_chart(ch,lv,*w); top=V._highest_within(ch,lv,*w)
            for i,j in zip(*np.nonzero(np.isfinite(h)&~la)): miss.append((w[0]+i,w[2]+j,float(h[i,j]),float(top[i,j])))
            for i,j in zip(*np.nonzero(np.isfinite(h)&la&np.isfinite(top)&(top<h-.05))): bank.append((w[0]+i,w[2]+j,float(h[i,j]),float(top[i,j])))
T=load_tide(); pos=lambda r,c:Position((r+layer.offset)*layer.step_sec/3600-90,(c+layer.offset)*layer.step_sec/3600-180)
print("cells the layer holds whose centre is no land:",len(miss))
cov=[]
for r,c,h,t in miss:
    p=pos(r,c); _,H=tide_span(T,p); drawn={}
    for tide in (H,1.0):
        k=0
        for off in range(12):
            own=destination(p,200+off*20,3000.); g=V.Ground(round(p.lat_deg/.05)*.05,rng.uniform(0,400),rng.uniform(0,400))
            for ring in V.coast_from(ch,own.lat_deg,own.lon_deg,tide,9000.,0,g)["rings"]:
                if ring["cell_m"]!=100: continue
                N=ring["n"]; kd=np.frombuffer(base64.b64decode(ring["kinds"]),np.uint8).reshape(N,N); hh=np.frombuffer(base64.b64decode(ring["heights_dm"]),"<u2").reshape(N,N)
                br,di=bearing_and_distance(own,p); no,ea=di*np.cos(np.radians(br)),di*np.sin(np.radians(br)); i=int((no-ring["mid_m"][0]+ring["half_m"])//100); j=int((ea-ring["mid_m"][1]+ring["half_m"])//100)
                k+=bool(kd[i,j]&0x7f)
        drawn[tide]=k
    print("  %.5f %.5f layer %.1f finest %.1f highest tide %.1f | drawn, of 12 grids: high water %d, at 1 m %d %s"%(p.lat_deg,p.lon_deg,h,t,H,drawn[H],drawn[1.0],"COVERS" if t<H else ""))
b2=[(r,c,h,t) for r,c,h,t in bank if t<tide_span(T,pos(r,c))[1]<h] if len(bank)<200000 else None
print("cells whose centre IS land, layer above the highest tide and every finer cell under it:",None if b2 is None else len(b2),"of",len(bank),"where the finest is lower than the layer");
for r,c,h,t in (b2 or [])[:6]: print("    %.5f %.5f"%(pos(r,c).lat_deg,pos(r,c).lon_deg),h,t)
