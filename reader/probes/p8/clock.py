import sys; sys.path[:0]=[".","tests"]
import time,tempfile,pathlib,os,threading
import tests.test_ship_gl as G, tests.test_picture_gl as T
from freesail.ui.painter import Painter
gg=G.held_game(pathlib.Path(tempfile.mkdtemp())); g=next(gg); d=g.driver; w=g.world
class C:
    def held(self): return ""
    def wants_chart(self,k): return False
    def draw(self,r,s): time.sleep(s-0.5); return "late"
p=Painter(canvas=C(),gl=True); d.set_compression(10); d.go(); time.sleep(1.5)
def st(what,t,k): print(what,"held %.1f s; ticks during and 3 s after %d; running %s, one clock thread %s, fault %s/%s, compression %s"%(t,w.clock.tick-k,d.running,sum("_clock_thread" in str(getattr(x,"_target","")) and x.is_alive() for x in threading.enumerate()),w.fault,d.fault,d.compression),flush=True)
k=w.clock.tick; a=time.time()
with d.lock: p.paint_for(w,T._seat(w),T.SHIP,"90","now")
t=time.time()-a; time.sleep(3); st("a door's call:",t,k)
T1=-1
real=w.tick; once=[1]
def tick(*a,**kw):
    if once: once.pop(); b=time.time(); p.paint_for(w,T._seat(w),T.SHIP,"90","now"); global T1; T1=time.time()-b
    return real(*a,**kw)
k=w.clock.tick; w.tick=tick; time.sleep(16); print("hooked",once,"tick" in w.__dict__,flush=True); st("inside the clock's own tick:",T1,k)
os._exit(0)
