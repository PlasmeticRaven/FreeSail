import sys; sys.path.insert(0,sys.argv[1]); from fleet import *
import os,time,tempfile,pathlib,threading
import tests.test_ship_gl as G, tests.test_picture_gl as T
from freesail.api import viewer_ships as V
from freesail.ui.painter import Painter
m=sys.argv[2]; V.SHIPS_PICTURED=int(sys.argv[2])
b=next(gb:=G.chromium()); g=next(gg:=G.held_game(pathlib.Path(tempfile.mkdtemp()))); d=g.driver
with d.lock: fleet(g.world,14,cap=12); g.world.run(121); d.emit_snapshot()
pg=G.open_page(b,g,"?view=webgl"); time.sleep(3); d.set_compression(float(sys.argv[3])); d.go()
p=Painter(gl=True); out=[]
def job():
  for f in ("90","135","270","45","225","90"):
    a=time.time()
    with d.lock: r=p.paint_for(g.world,T._seat(g.world),T.SHIP,f,"now")
    s=time.time()-a; out.append("%.1f s%s"%(s," NO PICTURE: "+r[:170] if isinstance(r,str) else " (%d ships, page %.2f)"%(p.record(r.id)["gl"]["ships"],p.record(r.id)["gl"]["total_ms"]/1000))); print(m,out[-1],p.canvas.last_error,flush=True); time.sleep(1)
t=threading.Thread(target=job); t.start(); t.join(50)
print("page open too, pictured<=%s at %sx"%(sys.argv[2],sys.argv[3]),out,p.canvas.last_error,flush=True); os._exit(0)
