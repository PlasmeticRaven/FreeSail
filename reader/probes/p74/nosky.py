"""V73: the deck's picture with and without the sky's light, and without all three parts' water. From the tree's root, a quiet machine."""
import sys,statistics; sys.path[:0]=[".","tests"]
import test_picture_gl as T
from freesail.ui.painter import Painter,ORBIT,Chromium
class Off(Chromium):
    def _serve(self,page):
        page.evaluate("() => { const r=ShipGL.render; ShipGL.render=function(c,s,f,h,o){ return r.call(this,c,s,f,h,Object.assign({},o,{skyLight:false})); }; }"); super()._serve(page)
w=T._world(12); w.run(60)
for name,cv in (("as it is",None),("no sky",Off())):
    p=Painter(gl=True,orbit=ORBIT,wait_s=60) if cv is None else Painter(canvas=cv,gl=True,orbit=ORBIT,wait_s=60)
    def go(d):
        pic=p.paint_for(w,T._seat(w),T.SHIP,d,"now","",{"deck":True}); return p.record(pic.id)["gl"]["total_ms"]
    go("90")
    ts=[go(d) for d in ("90","135","270","0","180")*2]; print(name,round(statistics.median(ts)),[round(t) for t in ts],flush=True); p.close()
