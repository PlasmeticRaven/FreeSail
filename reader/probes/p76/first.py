"""V75: the first picture of a painter just started, and the next, by the wall clock; frigate from her deck. From a tree's root."""
import sys,time; sys.path[:0]=[".","tests"]
import test_picture_gl as T
from freesail.ui.painter import Painter,ORBIT
w=T._world(12); w.run(60)
for r in range(2):
    p=Painter(gl=True,orbit=ORBIT,wait_s=60)
    for n in ("first","second","third"):
        a=time.time(); pic=p.paint_for(w,T._seat(w),T.SHIP,"90","now","",{"deck":True}); print(n,round(time.time()-a,1),"s; the page's own",p.record(pic.id)["gl"]["total_ms"] if not isinstance(pic,str) else pic,flush=True)
    p.close()
