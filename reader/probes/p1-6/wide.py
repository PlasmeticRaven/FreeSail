"""every mark of channel-west that stands above the highest tide by the finest ground near it: drawn from afar, 12 placings, at the highest tide"""
import sys,json,numpy as np,base64,random; sys.path[:0]=["."]
from freesail.api import viewer_coast as V
from freesail.world.chart import load_chart
from freesail.world.geo import Position,destination,bearing_and_distance
from freesail.world.regimes import tide_span
from freesail.world.tide import load_tide
ch=load_chart("channel-west"); T=load_tide(); rng=random.Random(9); out={}
gs=[(rng.uniform(0,400),rng.uniform(0,400)) for _ in range(6)]
def look(own,p,tide,g,reach=9000.):
    br,di=bearing_and_distance(own,p); no,ea=di*np.cos(np.radians(br)),di*np.sin(np.radians(br)); r=None
    for ring in V.coast_from(ch,own.lat_deg,own.lon_deg,tide,reach,0,V.Ground(round(own.lat_deg/.05)*.05,*g),40.)["rings"]:
        N=ring["n"]; i=int((no-ring["mid_m"][0]+ring["half_m"])//ring["cell_m"]); j=int((ea-ring["mid_m"][1]+ring["half_m"])//ring["cell_m"])
        if 0<=i<N and 0<=j<N:
            kd=np.frombuffer(base64.b64decode(ring["kinds"]),np.uint8).reshape(N,N); hh=np.frombuffer(base64.b64decode(ring["heights_dm"]),"<u2").reshape(N,N)
            if kd[i,j]&0x80: continue
            s=(slice(max(i-1,0),i+2),slice(max(j-1,0),j+2)); r=float(np.where((kd[s]&0x7f)>0,hh[s]/10,0).max())
    return r
fine=[l for l in ch.levels if l.cell_sec<3]
part,parts=int(sys.argv[2]),int(sys.argv[3])
fs=sorted((f for f in ch.features.values() if V._layer(ch,"2") and any(b["south"]<f.lat_deg<b["north"] and b["west"]<f.lon_deg<b["east"] for b in V._layer(ch,"2").boxes)),key=lambda f:f.id)[part::parts]
for f in fs:
    p=f.position; H=tide_span(T,p)[1]; tops=[]
    for lv in ch.levels:
        r=int((p.lat_deg+90)*3600/lv.cell_sec); c=int((p.lon_deg+180)*3600/lv.cell_sec); k=max(1,int(round(2.5/lv.cell_sec*1)))
        e=V._elevations(lv,r-k,r+k+1,c-k,c+k+1)
        if e is not None and np.isfinite(e).any(): tops.append(float(np.nanmax(e))); break
    if not tops or tops[0]<=H: continue
    own=destination(p,200.,3000.); out[f.id]=(round(tops[0],1),round(H,2),[look(own,p,H,g) for g in gs])
json.dump(out,open(sys.argv[1]+f".{part}","w")); print(len(fs),len(out))
