"""V75: another frigate 40 degrees on the bow: what is told of her at each distance. From a tree's root."""
import sys; sys.path[:0]=[".","tests"]
import test_picture_gl as T
from freesail.ui.painter import Painter,ORBIT
p=Painter(gl=True,orbit=ORBIT,wait_s=60)
for m in (2.2,2.3,2.35,2.4,2.45,2.5,2.6):
    w=T._sees("frigate-36",[("frigate",40.0,m*1852.0)]) if 0 else T._sees("frigate-36.yaml",[("frigate",40.0,m*1852.0)])
    s,a=T._from_her_deck(p,w,"40"); print(m,{k:s[k] for k in T.WHO if s.get(k)},'|',a[-110:],flush=True)
p.close()
