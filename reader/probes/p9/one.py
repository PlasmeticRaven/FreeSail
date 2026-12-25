import sys; sys.path[:0]=[".","tests","tools"]
import numpy as np
from freesail.api import viewer_coast as V
from freesail.world.chart import load_chart
c=load_chart("channel-west"); la=V._layer(c,"2"); lv=V._level_of(c,3.0)
for lat,lon in ((50.4446,-4.1712),(50.3546,-4.1946)):
    r,k=int((lat+90)*1200),int((lon+180)*1200); lvf=min(c.levels,key=lambda x:x.cell_sec)
    g=V._elevations(lvf,r*6,r*6+6,k*6,k*6+6); print(lat,lon,np.round(g,1).tolist() if g is not None else None,"3s",lv.value(r,k),"tide",V._highest_tides(np.array([[True]]),r,k,1/1200))
