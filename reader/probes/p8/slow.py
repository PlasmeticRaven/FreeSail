import sys; sys.path.insert(0,sys.argv[1]); from fleet import *
import statistics,os,time,tempfile,pathlib,json
import tests.test_ship_gl as T
from freesail.api import queries
n=int(sys.argv[2]); cap=int(sys.argv[3]); comp=float(sys.argv[4]); tree=os.path.basename(os.getcwd())
b=next(gb:=T.chromium()); g=next(gg:=T.held_game(pathlib.Path(tempfile.mkdtemp()))); d=g.driver
with d.lock: fleet(g.world,n,cap=cap); g.world.run(121); d.emit_snapshot()
seen=len(g.world.readings.value("strangers")["items"])
pg=T.open_page(b,g,"?view=webgl"); 
want=min(seen,(n if tree!="old" else 4))
try: pg.wait_for_function("k=>FreeSailApp.drawShip()||1",arg=0); time.sleep(4)
except Exception as e: print(e)
r=pg.evaluate("""()=>{const A=FreeSailApp,cv=document.getElementById('ship-gl'),gl=cv.getContext('webgl2'),px=new Uint8Array(4),S=A.state;
 let N=0;const rr=ShipGL.render;ShipGL.render=function(c,s,f,h,o){N=o.others.length;return rr.apply(this,arguments)};
 const run=(fresh)=>{const ts=[];for(let i=0;i<7;i++){ if(fresh){const s=JSON.parse(JSON.stringify(S.snapshot)); (s.ships||[]).forEach(x=>{delete x.seen;x.snap.wind.apparent_angle+=0.001*(i+1)}); S.snapshot=s;}
  const t=performance.now();A.drawShip();gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);ts.push(performance.now()-t)} ts.sort((a,b)=>a-b);return Math.round(ts[3])};
 const a=run(false),b=run(true);ShipGL.render=rr;return [N,a,b]}""")
c0=time.perf_counter()
for _ in range(5): snap=d.snapshot()
ms=(time.perf_counter()-c0)*200
pg.context.new_cdp_session(pg).send("Emulation.setCPUThrottlingRate",{"rate":5}); d.set_compression(comp); d.go(); t=time.time(); out=[]
for i in range(3):
    time.sleep(6); tick=pg.evaluate("()=>FreeSailApp.state.snapshot.tick"); out.append((round(time.time()-t),g.world.clock.tick-tick))
ran=g.world.clock.tick; el=time.time()-t
d.hold()
from freesail.world import crews
print("awake",len(crews.crewed(g.world)),end=" ");print("%s in sight %d cap %d drawn %d: frame %d ms, with fresh snapshot %d ms; snapshot %.1f ms %d KB; at %gx (real s, ticks behind) %s"%(tree,seen,cap,r[0],r[1],r[2],ms,len(json.dumps(snap))//1024,comp,out),flush=True); os._exit(0)
