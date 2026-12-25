import sys,os; sys.path[:0]=[".","tests"]
import numpy as np
from freesail.api import viewer_coast as V
from freesail.world.chart import load_chart
from freesail.world.geo import destination
from freesail.world.regimes import tide_span
from freesail.world.tide import load_tide
import tests.test_coast_in_sight as T
M="drakes-island mount-batten plymouth-mewstone star-castle peninnis-head round-island-scilly nornour annet hugh-town brest-castle perharidy-point batz-st-pol pendennis-castle pierre-blanche-bas grand-chateau-aux-anglois".split()
c=load_chart("channel-west"); f=c.features; out=[]; f=f if isinstance(f,dict) else {x.id:x for x in f}
for m in M:
    at=f[m].position; top=tide_span(load_tide(),at)[1]; row=[]
    for off in (800.,3000.,5000.):
        best=None
        for br in (200.,20.):
            own=destination(at,br,off); s=V.coast_from(c,own.lat_deg,own.lon_deg,top,V.COAST_REACH_M,0)
            dn,de=T._offset(own,at); rg=T._rings(s); hs=[]
            ring=next((x for x in sorted(rg,key=lambda x:x["cell_m"]) if T._cell(x,dn,de) is not None),None)
            if ring is None: continue
            i,j=T._cell(ring,dn,de); k=max(1,round(120/ring["cell_m"])); w=(slice(max(i-k,0),i+k+1),slice(max(j-k,0),j+k+1)); h=ring["h"][w][ring["kind"][w]!=V.NONE]
            v=float(np.nanmax(h)) if h.size else 0.0; best=(ring["cell_m"],round(v,1)) if best is None or v<best[1] else best
        row.append(best)
    out.append((m,round(top,1),row))
print(os.path.basename(os.getcwd())); [print("  %-26s top %.1f  0.8/3/5 km: %s"%(a,b,r)) for a,b,r in out]
