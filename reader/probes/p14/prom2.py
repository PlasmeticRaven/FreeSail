# a merchantman of the business's bound for St Malo, met by the player's ship lying in the bay
import sys,time; sys.path[:0]=[".","tests"]
from tests.test_ports import _off_st_malo
from freesail.world import business as B
from freesail.world.geo import Position, bearing_and_distance as bd
hr,wind=int(sys.argv[1]),float(sys.argv[2]); at=(48.665,-2.272)
w=_off_st_malo(hr,wind,at=at); B.Business._follow=lambda s:None; b=B.Business(w,1.0); P=w.ports.ports["st-malo"]
for o in ("bring the ship to an anchor",): print(w.submit(o).text[:200])
w.run(900); print("player",w.position,[ (e.kind,e.text[:90]) for e in list(w.log)[-3:]])
v=b._put("trade","merchant brig","denmark","Alpha",Position(48.80,-2.25),sys.argv[4] if len(sys.argv)>4 else "bound for St Malo","x","s"); last=None; t=time.time()
hrs=float(sys.argv[3])
for i in range(int(hrs*6)):
    w.run(600); c=getattr(v,"crew",None); cap=getattr(c,"captain",None) if c is not None else None; br=v.brain
    k=(v.detail,v.done,str(v.plan[:1])[:70],getattr(br,"state",None),getattr(cap,"state",None),getattr(getattr(cap or br,"intent",None),"done",None))
    if k!=last: print("%.1fh"%(w.clock.tick/3600),"road %.1f bay %.1f from me %.1f"%tuple(bd(v.position,x)[1]/1852 for x in (P.anchorage.position,P.outer_road.position,w.position)),k,flush=True); last=k
print("END %.1fh"%(w.clock.tick/3600),k,"road %.1f"%(bd(v.position,P.anchorage.position)[1]/1852),"%.0f s"%(time.time()-t))
if c is not None: [print(e.tick,e.kind,e.text[:230]) for e in c.log if e.kind.startswith(("captain.","ship.agr","ship.anch","ship.brou","port.","order.","ship.refl"))][:0]
