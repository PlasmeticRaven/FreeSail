"""The highest ground on the best way (the sill) from each cut-off water to the open sea, old and new; and its tide."""
import numpy as np, heapq, sys, os
sys.path.insert(0,"/home/user/wt-2bii"); os.chdir("/home/user/wt-2bii")
src=open("/scratch/p147/2bii/works.py").read(); exec(src[src.index("def comps"):src.index("for hid in")])
from freesail.world.tide import load_tide
from freesail.world.geo import Position
from freesail.world import regimes as G
t=load_tide(); B="/scratch/p147/2bii/"
def sill(z,s,main):
    R,C=z.shape; best=np.full(z.shape,np.inf,np.float32); q=[(float(z[s]),s,s)]; best[s]=z[s]; at={}
    while q:
        h,(i,j),top=heapq.heappop(q)
        if h>best[i,j]: continue
        if main[i,j]: return h,top
        for u,v in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if 0<=u<R and 0<=v<C and np.isfinite(z[u,v]):
                n=max(h,float(z[u,v]))
                if n<best[u,v]: best[u,v]=n; heapq.heappush(q,(n,(u,v),(u,v) if z[u,v]>=h else top))
    return None,None
P=[("falmouth-helford","the Truro river, King Harry reach",50.2220,-5.0200),("falmouth-helford","the Percuil",50.1590,-5.0022),("brest-iroise","Brest's mooring in the Penfeld",None,None),("plymouth-cawsand","by Mount Batten, 96 cells",50.3608,-4.1138),("brest-iroise","the naval port, 372 cells",48.3800,-4.5037),("scilly","by New Grimsby, 146 cells",49.9669,-6.3490),("roscoff","by the Lavandière, 281 cells",48.7217,-4.0285)]
from freesail.world.ports import load_port, port_files
from freesail.world.chart import load_chart
m=load_port(port_files()["brest"],load_chart("channel-west")).mooring.position
for hid,name,la,lo in P:
    if la is None: la,lo=m.lat_deg,m.lon_deg
    lohi=G.tide_span(t,Position(la,lo)); out=[]
    for tag in("b2i","s4"):
        a=np.load(f"{B}{tag}/{hid}.npz"); z=a["el"]; w=np.nan_to_num(z,nan=9)<0; l=comps(w); main=l==np.bincount(l[l>=0]).argmax()
        i,j=int((la*3600-a["lat0"])*2),int((lo*3600-a["lon0"])*2)
        # the deepest cell close by
        W=z[i-14:i+15,j-14:j+15]; k=np.unravel_index(np.nanargmin(W),W.shape); s=(i-14+k[0],j-14+k[1]); h,p=sill(z,s,main if not main[s] else (main&(np.indices(z.shape)[0]<0)))
        if main[s]:
            # open already: the sill to the deepest water of the patch
            deep=np.unravel_index(np.nanargmin(np.where(main,z,np.nan)),z.shape); g=np.zeros(z.shape,bool); g[deep]=True; h,p=sill(z,s,g)
        out.append(f"{tag}: pool {z[s]:.1f} m, sill {h:+.1f} m at {(a['lat0']+(p[0]+.5)*.5)/3600:.4f} N {(a['lon0']+(p[1]+.5)*.5)/3600:.4f} W")
    print(name,"| tide %.1f to %.1f m |"%lohi," | ".join(out))
