# a shorter wait stands for a slower machine: is a picture lost with the telling that comes without it?  sweep.py NSHIPS WAIT...
from lib import *
import freesail.ui.painter as M
n=int(sys.argv[1]); waits=[float(x) for x in sys.argv[2:]]
w=world(pos=(37.0,-0.5)); w.crewed_settings={"cap":12}
for i in range(n): put(w,["frigate","seventy-four","merchant brig","cutter"][i%4],"britain",at(w,90+25+2.2*i,900+230*i),"patrolling off Cartagena within 5 miles",name="S%d"%i)
w.run(61); p=Painter(gl=True,orbit=ORBIT)
half=M.TELL_SHARE
def go(share,wait):
    M.TELL_SHARE=share; p.gl_wait_s=wait; t=time.time(); m=p.paint_for(w,seat(w),SHIP,"38","now","",{"deck":True}); dt=time.time()-t
    lost=isinstance(m,str); r=None if lost else (p.record(m.id) or {}).get("gl",{}).get("in_frame"); 
    out="%.1f s %s"%(dt,("LOST: "+m[:90]) if lost else ("untold" if r and r.get("untold") else "told %s"%({k:r[k] for k in ("shown","hidden","behind","far")} if r else None)))
    if lost:
        for _ in range(60):
            time.sleep(.5)
            if not p._canvas.held() if hasattr(p,"_canvas") and hasattr(p._canvas,"held") else True: break
        time.sleep(6)
    return out
print("warm",go(half,30.),flush=True); print("warm",go(half,30.),flush=True)
for wt in waits:
    for _ in range(2): print("wait %.1f s (page's bound %.1f) | no telling: %s | telling: %s"%(wt,wt*M.PAGE_BOUND,go(0.,wt),go(half,wt)),flush=True)
p.close()
