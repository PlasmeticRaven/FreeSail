"""V48: a consort's boat swamped as she tows: who was in her, and where each is after. `who.py [named]` from a tree's root."""
import sys
sys.path[:0]=["tests","."]
from tests.test_tow import _with_a_consort
from freesail.world.boats import lose_boat
def one(named):
    w,h=_with_a_consort(); reg=w.registry
    print("== a named person of hers in the boat too" if named else "== her oarsmen alone"); print(h.submit("tow her with the boat to the NE").text[:150])
    b=h.dealings.boat.hull; w.run(60)
    def hands():
        return {k:getattr(h.people,k) for k in ("complement","hands","men","crew") if isinstance(getattr(h.people,k,None),(int,float))}
    who=list(reg.aboard(b)); extra=[]
    if named:
        p=next(p for p in reg.aboard(h.id) if p.name and "aptain" not in str(getattr(p,"rate","")) and p is not h.people.captain); p.hull=b; who.append(p); extra.append(p)
    every=[p.name for p in reg.people] if hasattr(reg,"people") and not callable(reg.people) else None
    print("in her:",[(p.name,getattr(p,"rate",None) or getattr(p,"role",None),p.home==b) for p in who],"ship",h.id,"hands",hands())
    print("SAID:",lose_boat(h,h,"swamped","swamped in a heavy sea"))
    def state(tag):
        rows=[(p.name,"dead" if p.dead else "alive",p.hull,p.where) for p in who]; on={p.name:[k for k in [*w.hulls,b] if p in reg.aboard(k)] for p in who}
        print(tag,"listed",b in w.hulls,"vessel",w.vessels.get(b) is not None,"| aboard the boat",[p.name for p in reg.aboard(b)],"|",rows,"| on musters",on,"hands",hands(),"| still in the registry",[p.name for p in who if any(q is p for q in (reg.people.values() if isinstance(getattr(reg,'people',None),dict) else getattr(reg,'people',[]) or []))])
    state("at once:"); w.run(70); state("a minute on:")
    print("her log:",[e.text[:160] for e in h.log if e.kind=="boat.lost"],"\nfault",w.fault)
one(False); one(True)
