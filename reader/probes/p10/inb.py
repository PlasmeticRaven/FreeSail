import sys; sys.path[:0]=[".","tests"]
exec(open(sys.argv[1]).read().split("def go(")[0])
from freesail.world import business as B
import freesail.world.ships as Sh
from freesail.world.geo import Position
b=w.business
if b is None: b=B.Business(w,1.0) 
last=[]
real=Sh.land_crossing
def lc(world,start,plan):
    r=real(world,start,plan); last.append((r,start,[(l[0],str(l[1]) if len(l)>1 else "") for l in plan])); return r
Sh.land_crossing=lc
if hasattr(B,"land_crossing"): B.land_crossing=lc
names=iter("Alpha Bravo Charlie Delta Echo Foxtrot Golf Hotel India Juliet Kilo Lima Mike Nora Oscar Papa Quebec Romeo Sierra Tango Uni Vic Whi".split())

from freesail.world.ships import approach_plan, port_course
import inspect
V=[]
for q in ((48.9,-2.9),(49.3,-2.9),(49.6,-2.9),(48.95,-2.4),(49.9,-2.4),(50.2,-1.2),(50.4,-2.9)):
    s=Position(*q); last.clear()
    v=b._put("trade","merchant brig","britain",next(names),s,"bound for St Malo","x","at the edge"); last2=list(last)
    p=real(w,s,to_first_anchor(_plan_of_legs(pl.legs_for(read_intent(w,"bound for St Malo"),s))))
    print("from sea",q,"to St Malo:","DRAWN" if v is not None else "REFUSED",[r for r,_,_ in last2 if r][:1],"| to her first anchor:",p or "clear",flush=True)
    if v is not None: V.append(v)
v=b._put("trade","merchant brig","britain",next(names),Position(49.3,-2.9),"bound for Weymouth","x","at the edge"); print("control, to Weymouth:",v is not None)
if v is not None:
    try: c=port_course(w,v,P["st-malo"]); print("a far ship told to shape for St Malo:",real(w,v.position,c) or "clear", len(c),"legs")
    except Exception as x: print("port_course",repr(x)[:300])
a=P["st-malo"].anchorage.position
for t in ("49 06.7 N 3 07.6 W","50 21.4 N 0 52.2 W"):
    last.clear(); v=b._put("trade","merchant brig","britain",next(names),a,"bound for "+t,"x","at anchor",departing="st-malo"); print("out from St Malo to",t,v is not None,[r for r,_,_ in last if r][:1])
