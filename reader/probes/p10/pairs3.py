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
for a,c in [("st-malo",x) for x in ids if x!="st-malo"]+[(x,"st-malo") for x in ids if x!="st-malo"]+[("st-helier","weymouth"),("weymouth","poole")]:
    last.clear()
    try: v=b._put("trade","merchant brig","britain",next(names),P[a].anchorage.position,"trade 50 tons of salt from %s to %s"%(P[a].name,P[c].name),"x","at anchor",departing=a)
    except Exception as x: print(a,c,repr(x)[:150]); continue
    print(a,"->",c,"DRAWN" if v is not None else "refused",[r for r,_,_ in last if r][:2],flush=True)
from freesail.world.geo import bearing_and_distance as bd
for a,c in (("alderney","st-malo"),("weymouth","st-malo"),("portsmouth","st-malo"),("st-malo","st-helier")):
    last.clear(); b._put("trade","merchant brig","britain",next(names),P[a].anchorage.position,"trade 50 tons of salt from %s to %s"%(P[a].name,P[c].name),"x","at anchor",departing=a)
    r,s0,pl_=[x for x in last if x[0]][0]; print("==",a,c,r); 
    legs=[l for l in _plan_of_legs(pl.legs_for(read_intent(w,"bound for "+P[c].name),P[a].anchorage.position,departing=a))]
    q=P[a].anchorage.position
    for l in legs:
        if len(l)>1 and isinstance(l[1],Position): print("  ",l[0],"%.4f %.4f"%(l[1].lat_deg,l[1].lon_deg),str(l[2])[:40] if len(l)>2 else "","%.1f nm"%(bd(q,l[1])[1]/1852),"CROSSES" if real(w,q,[l]) else ""); q=l[1]
        else: print("  ",l[:2])
