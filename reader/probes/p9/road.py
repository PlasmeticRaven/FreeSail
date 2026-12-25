import sys; sys.path[:0]=[".","tests"]
import numpy as np
from freesail.api import viewer_coast as V
from freesail.world.chart import load_manifest, load_chart
from freesail.world.geo import destination, Position
import tests.test_coast_in_sight as T
a=load_chart("channel-west"); b=T._chart_of_its_own("channel-west",load_manifest())
print("same class",type(a) is type(b),"levels",[l.cell_sec for l in a.levels]==[l.cell_sec for l in b.levels],"heights",[h.key for h in a.heights],[h.key for h in b.heights],"cache",a.heights[0].cache_size,"own layers",a.heights[0] is not b.heights[0])
calls=[]; 
for n in ("_read_block","_covers","_land_of_the_chart","_reader_block"):
    f=getattr(V,n); setattr(V,n,(lambda f,n:lambda *x,**k:(calls.append(n),f(*x,**k))[1])(f,n))
at=Position(*T.BANKS["falmouth"]); own=destination(at,200.0,3000.0)
for nm,c in (("shipped",a),("its own",b)):
    calls.clear(); s=V.coast_from(c,own.lat_deg,own.lon_deg,1.0,7000.0,0); d={k:calls.count(k) for k in set(calls)}; print(nm,sorted(d.items()))
    globals()[nm.replace(" ","_")]=s
ra,rb=T._rings(shipped),T._rings(its_own); print("same coast before anything is put in",all(np.array_equal(x["h"],y["h"],equal_nan=True) and np.array_equal(x["kind"],y["kind"]) for x,y in zip(ra,rb)))
sh=V._layer(a,"2"); r,c=int((at.lat_deg+90)*1200),int((at.lon_deg+180)*1200); T._held_from_afar(V._layer(b,"2"),r,c,6.1); print("shared chart untouched",sh.window(r,r+1,c,c+1))
