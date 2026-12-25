# one drawing for several ships: each ship's mark by a drawing of her own over the WHOLE frame, against what the page says
from lib import *
import random
from freesail.ui.painter import _about
def solid(D):
    m=D>=8; b=m[:-1,:-1]&m[1:,:-1]&m[:-1,1:]&m[1:,1:]; k=np.zeros_like(m); k[:-1,:-1]|=b; k[1:,:-1]|=b; k[:-1,1:]|=b; k[1:,1:]|=b; return float((D**2*(m&k)).sum())
w=world(pos=(37.0,-0.5)); w.crewed_settings={"cap":12}; kinds=["frigate","seventy-four","merchant brig","cutter"]
for i in range(12): put(w,kinds[i%4],"britain",at(w,90+25+2.2*i,900+230*i),"patrolling off Cartagena within 5 miles",name="S%d"%i)
w.run(61); pic,base=ask(w,"38",deck=True); rnd=random.Random(int(sys.argv[1])); bad=0
for n in range(int(sys.argv[2])):
    r=copy.deepcopy(base); gl=n%3; half=(8,1.5,.8)[gl]; r["aim"]["glass"]=gl; mid=math.degrees(0)+38
    ss=r["snapshot"]["ships"]; k=rnd.choice((4,8,12)); r["snapshot"]["ships"]=ss=ss[:k]
    r["aim"]["turn_deg"]=mid
    for s in ss:
        b=math.radians(mid+rnd.uniform(-half,half)); d=rnd.uniform(*((250,2500),(900,6000),(2000,9000))[gl]); s["at"]=[d*math.cos(b),d*math.sin(b)]+s["at"][2:]; s["heading"]=rnd.uniform(0,6.28)
        if "range_m" in s: s["range_m"]=d
    g=draw(r); fr=g["record"]["gl"]["in_frame"]; mine=[solid(np.abs(g["img"][30:]-draw(without(r,s["key"]))["img"][30:]).max(2)) for s in ss]
    a=sorted(int(x) for x in fr.get("strong",[]) if x>0); b=sorted(int(x) for x in mine if x>0); said=fr.get("shown"); true=sum(x>=20000 for x in mine); ok=said==true and len(a)==len(b); bad+=not ok
    worst=max([abs(x-y)/max(x,y,1) for x,y in zip(a,b)] or [0]); print(n,"ships",k,"glass",gl,"said",{q:fr.get(q) for q in ("shown","hidden","behind","far","untold")},"mine in it",true,"OK" if ok else "!!","worst part %.3f"%worst,"%.1f s"%g["wall"],(a,b) if worst>.05 or not ok else "",flush=True)
    if not ok: save(g,"set_%s_%d"%(sys.argv[1],n))
print("wrong",bad)
