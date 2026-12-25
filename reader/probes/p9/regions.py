import sys; sys.path[:0]=[".","tests"]
import numpy as np, os
from freesail.api import viewer_coast as V
from freesail.world.chart import load_manifest, load_chart
m=load_manifest(); print({k:[(t,len(v)) for t,v in s["tiles"].items()] for k,s in m["regions"].items()}, "charts",list(m.get("charts") or {}))
for reg in sys.argv[1:]:
    c=load_chart(reg); la=V._layer(c,"2")
    if la is None: print(reg,"no layer"); continue
    lv=V._level_of(c,la.step_sec); n=V.BLOCK; by={}
    if lv is None: continue
    fine=[x for x in c.levels if x.cell_sec<lv.cell_sec]
    for t in m["regions"][reg]["tiles"].get("3",[]):
        nm=str(t.get("harbour")); la0,lo0=t["south_sec"]/3600,t["west_sec"]/3600

        r0,c0=int((la0+90)*1200),int((lo0+180)*1200)
        for br in range(r0//n,(r0+130)//n+1):
            for bc in range(c0//n,(c0+130)//n+1): by.setdefault(nm,set()).add((br,bc))
    for nm,bl in by.items():
        u=e=0; ex=None
        for br,bc in bl:
            w=(br*n-1,(br+1)*n+1,bc*n-1,(bc+1)*n+1); h=np.asarray(la.window(*w)); top=V._highest_within(c,lv,*w); a=np.isfinite(h)&np.isfinite(top)
            if not a.any(): continue
            hi=V._highest_tides(a,w[0],w[2],lv.cell_sec/3600); un=(a&(top<hi))[1:-1,1:-1]; co=V._covers(c,lv,la,br*n,bc*n); u+=int(un.sum()); e+=int((co&~un).sum())
            if un.any() and ex is None: i,j=np.argwhere(un)[0]; ex=(round((br*n+i+.5)/1200-90,5),round((bc*n+j+.5)/1200-180,5),round(float(h[i+1,j+1]),1),round(float(top[i+1,j+1]),1))
        print(reg,nm,"blocks",len(bl),"whole under the tide",u,"by middle",e,"e.g.",ex,flush=True)
