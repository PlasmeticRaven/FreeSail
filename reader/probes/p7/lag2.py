import sys,time,tempfile,pathlib,os
sys.path[:0]=[".","tests"]
import test_ship_gl as T
slow=int(sys.argv[1]); comp=float(sys.argv[2])
b=next(gb:=T.chromium()); g=next(gg:=T.held_game(pathlib.Path(tempfile.mkdtemp()))); d=g.driver
pg=T.open_page(b,g,"?view=webgl")
if slow: pg.evaluate("ms=>{const G=ShipGL,r=G.render;G.render=function(){const e=performance.now();while(performance.now()-e<ms){}return r.apply(this,arguments)}}",slow)
d.set_compression(comp); d.go(); t=time.time(); n0=len(g.sent)
out=[]
for i in range(3):
    time.sleep(8)
    try: tick=pg.evaluate("()=>FreeSailApp.state.snapshot.tick")
    except Exception as e: tick=None
    out.append((round(time.time()-t,1),d.world.clock.tick-tick)); print(out[-1],flush=True)
sent=len(g.sent)-n0; el=time.time()-t
d.hold(); h=time.time(); end=d.world.clock.tick
try:
    pg.wait_for_function("n=>FreeSailApp.state.snapshot.tick>=n && !FreeSailApp.state.driver.running",arg=end,timeout=20000,polling=100); c="%.1f s after the hold"%(time.time()-h)
except Exception: c="not caught up 20 s after the hold, behind %d"%(end-pg.evaluate("()=>FreeSailApp.state.snapshot.tick"))
print("draw +%d ms at %gx: %.1f messages/s; (real s, ticks behind) %s; caught up %s"%(slow,comp,sent/el,out,c),flush=True); os._exit(0)
