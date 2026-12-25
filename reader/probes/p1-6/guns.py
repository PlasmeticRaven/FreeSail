import sys,math,collections; sys.path.insert(0,".")
from tests.test_known_truths import SEED,_a_cutter_crewed,_action_scenario
from freesail.api.session import make_world
import dataclasses
def go(q,fog):
    sc=_action_scenario(); w=make_world(SEED,"data/ships/cutter.yaml",sc)
    v,e=_a_cutter_crewed(w,math.degrees(w.ship.heading)+90,900.0,nation="britain")
    if fog:
        for h in (w,e): pass
        import freesail.world.signals as S
        S.light_now.__globals__["light_now"]=lambda x:"fog"
        import freesail.orders.signals as O
    w.run(10)
    if q: print(" ",w.submit("clear for action").text[:60]); w.run(900)
    b=w.ship.extra.get("battery"); mag=getattr(w.ship,"stores",None)
    st=lambda:(sorted((g.id,g.loaded,g.run_out,g.cast_loose,g.fired) for g in w.ship.guns.values()), {k:repr(x)[:80] for k,x in vars(b).items() if "powder" in k or "cart" in k} if b else None)
    a=st(); n=len(w.log)
    r=w.submit("make the signal to tack in the fog" if 0 else "make fog signal to tack"); print(" ",r.kind,r.text[:140]); 
    if r.kind=="order.rejected": r=w.submit("make the signal to tack"); print(" ",r.kind,r.text[:140])
    w.run(240); print("  guns & powder unchanged:",a==st()); 
    for x in list(w.log)[n:]: print("   ours",x.severity.value,x.kind,x.text[:150])
    for x in list(e.log)[-6:]:
        if "signal" in x.kind or "fires" in x.text: print("   theirs",x.severity.value,x.kind,x.text[:150])
    print("  rounds",getattr(w.ship.extra.get("battery"),"rounds",None))
for q in(False,True): print("at quarters" if q else "guns secured"); go(q,True)
