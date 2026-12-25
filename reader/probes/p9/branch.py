import sys,os; sys.path[:0]=[".","tests"]
import numpy as np
from freesail.api import viewer_coast as V
from freesail.world.chart import load_chart
import tests.test_coast_in_sight as T
c=load_chart("channel-west"); la=V._layer(c,"2"); lv=V._level_of(c,la.step_sec); n=V.BLOCK
tot=[0,0]
for br,bc in T.BLOCKS:
    r0,r1,c0,c1=br*n-1,(br+1)*n+1,bc*n-1,(bc+1)*n+1
    h=np.asarray(la.window(r0,r1,c0,c1)); top=V._highest_within(c,lv,r0,r1,c0,c1); a=np.isfinite(h)&np.isfinite(top); hi=V._highest_tides(a,r0,c0,lv.cell_sec/3600)
    under=(a&(top<hi))[1:-1,1:-1]; cov=V._covers(c,lv,la,br*n,bc*n); tot[0]+=under.sum(); tot[1]+=(cov&~under).sum()
    print((br,bc),"whole under the tide",int(under.sum()),"by its middle",int((cov&~under).sum()))
print(os.path.basename(os.getcwd()),"all",tot)
for k,(lat,lon) in T.BANKS.items():
    r,cc=int((lat+90)*1200),int((lon+180)*1200)
    print(k,"held about",np.round(la.window(r-1,r+2,cc-1,cc+2),1).tolist(),"top",V._highest_within(c,lv,r,r+1,cc,cc+1)[0,0],"3s grid",lv.value(r,cc) if hasattr(lv,"value") else "")
for lat,lon in ((50.3558,-4.1535),(50.3450,-4.1480)):
    r,cc=int((lat+90)*1200),int((lon+180)*1200); print("island",lat,"3s grid about",[[lv.value(r+i,cc+j) for j in(-1,0,1)] for i in(-1,0,1)],"heights",np.round(la.window(r-2,r+3,cc-2,cc+3),1).tolist())
