"""Islets that are hollow on the chart: a small body of ground (at or over the datum) in open water with deep water shut up inside it.
python3 hollow.py ROOT OUT.json [level]: each tile with its neighbours to the north and east, level 3 then level 2 (where no level 3 lies)."""
import sys,os,json,glob; root=sys.argv[1]; sys.path[:0]=[root,"/tmp/claude-0/s/090418368502/scratchpad/py"]; os.chdir(root)
import numpy as np; from scipy import ndimage as nd
from pathlib import Path
from freesail.world.chart import Tile
out={}
def key(p): a,b=Path(p).stem.split("_"); return int(a),int(b)
for level in (3,2):
    T={key(p):p for p in glob.glob(f"data/charts/tiles/{level}/*.npz")}
    if not T: continue
    t0=Tile.load(Path(next(iter(T.values())))); n=t0.elevation.shape[0]; span=int(round(n*t0.cell_sec)); cache={}
    def arr(k):
        if k not in T: return None
        if k not in cache:
            t=Tile.load(Path(T[k])); e=t.elevation.astype(float)*t.unit_m; e[t.elevation==t.nodata]=np.nan; cache[k]=(e,t.cell_sec)
            if len(cache)>40: cache.pop(next(iter(cache)))
        return cache[k][0]
    print("level",level,len(T),"tiles of",t0.elevation.shape,"span",span,"cell",t0.cell_sec,flush=True)
    for (la,lo) in sorted(T):
        A=arr((la,lo)); M=np.full((2*n,2*n),np.nan)
        for i in (0,1):
            for j in (0,1):
                a=arr((la+i*span,lo+j*span))
                if a is not None: M[i*n:(i+1)*n,j*n:(j+1)*n]=a   # row 0 is the south edge if the tiles say so (checked by a known islet)
        g=np.nan_to_num(M,nan=-999.)>=-0.3   # ground within 0.3 m of the datum shuts it
        if not g.any(): continue
        L,N=nd.label(g,structure=np.ones((3,3))); sl=nd.find_objects(L)
        for q,s in enumerate(sl,1):
            r,c=s
            if r.start==0 or c.start==0 or r.stop==2*n or c.stop==2*n: continue
            if r.start>=n and c.start>=n: continue   # the neighbour's own to count
            b=L[s]==q; h=nd.binary_fill_holes(b)&~b
            if not h.any(): continue
            d=-M[s][h]; d=d[np.isfinite(d)&(d<900)]
            if not d.size or d.max()<2: continue
            cs=t0.cell_sec; lat=(la+(r.start+r.stop)/2*cs)/3600; lon=(lo+(c.start+c.stop)/2*cs)/3600; m2=(cs*30.89)**2*np.cos(np.radians(lat))
            whole=(b|h).sum()*m2; pool=(d>=2).sum()*m2
            if whole>4e6 or pool<400: continue
            top=float(np.nanmax(M[s][b])); z=(level,round(lat,4),round(lon,4))
            out[str(z)]=dict(level=level,lat=round(lat,5),lon=round(lon,5),whole_m2=round(whole),pool_m2=round(pool),deepest=round(float(d.max()),1),top=round(top,1))
json.dump(list(out.values()),open(sys.argv[2],"w"),indent=0); print(len(out),"hollow bodies")
