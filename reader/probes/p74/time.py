"""V73: how long a model's picture takes in the page, from off her and from her deck, on one tree. Run from a tree's root, on a quiet machine."""
import sys,statistics; sys.path[:0]=[".","tests"]
import test_picture_gl as T
from freesail.ui.painter import Painter,ORBIT
w=T._world(12); w.run(60)
p=Painter(gl=True,orbit=ORBIT,wait_s=60)
def go(deg,aim):
    pic=p.paint_for(w,T._seat(w),T.SHIP,deg,"now","",aim) if aim else p.paint_for(w,T._seat(w),T.SHIP,deg,"now")
    assert not isinstance(pic,str),pic
    return p.record(pic.id)["gl"]["total_ms"]
go("90",None)
for name,aim in (("off her",None),("deck",{"deck":True}),("deck again",{"deck":True}),("main top",{"deck":True,"stand":{"place":"tops"}})):
    ts=[go(d,aim) for d in ("90","135","270","0","180")]
    print(name,"median %.0f ms"%statistics.median(ts),[round(t) for t in ts],flush=True)
p.close()
