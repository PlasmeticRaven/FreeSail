# ruff: noqa
"""Where the leave meets the boat: python joined.py make|load <dir> [scene ...]. A step is an order at
the prompt; "@ ..." the world's order; "!seat X" / "!seat us" an officer seated; "!run n"; "!down us"."""
import sys, shutil, traceback
from pathlib import Path
from freesail.agents import Fake, Harness, SamplingPolicy
from freesail.agents.agent import officer
from freesail.agents.model import Reply
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import reports
O="officer of the watch"
AWAY,HOME,CA,CH="> off","< off","> cap","< cap"
G=["tell the officer to set the royals","you may tack ship"]
SC={
 "off_visiting":["!seat us",*G,AWAY],                                  # saved while he is away
 "off_home":["!seat us",*G,AWAY,HOME],
 "off_taken_back":["!seat us",*G,AWAY,"tell the officer belay that",HOME],
 "off_no_while_away":["!seat us",*G,AWAY,"you may not tack ship",HOME],
 "cap_home":["!seat us",*G,CA,CH,"tell the officer do not tack ship"],
 "cap_visiting":["!seat us","!seat X",*G,CA,"tell the officer to set the royals","you may heave to"],
 "cap_says_no":["!seat us","!seat X","tell the officer to set the royals",CA,"tell the officer do not set the royals","tell the officer belay that","you may not set the royals"],
 "both_by_name":["!seat us",*G,AWAY,CA,"tell {off} do not tack ship","{off}, belay that","you may not set the royals",CH,HOME],
 "both_home_after":["!seat us",*G,CA,CH,AWAY,HOME,"tell the officer do not tack ship"],
 "cap_no_then_home":["!seat us","!seat X","tell the officer to set the royals",CA,"tell the officer belay that",CH,"you may tack ship"],
 }
def seat(h):
    s=Harness(h,officer(SamplingPolicy.in_lockstep(300,"notable","urgent"),world=h),Fake([lambda l,t: Reply()],loop=True),save=lambda *_:None); s.model_name,s.door="the fake","runner"; s.start(); return s
def play(n,say=False):
    from tests.test_between_hulls import _brig_alongside
    w,b,x=_brig_alongside(); us=w.first_hull; names=dict(off=us.stations.holder(O).name,cap=us.people.captain.name,ours=us.ship.name); ref=[]; man0={}
    for st in SC[n]:
        t=st.format(**names)
        if t=="!seat us": seat(us)
        elif t=="!seat X": seat(x)
        elif t.startswith("!run"): w.run(int(t.split()[1]))
        elif t=="!rehome":
            m=us.stations.holder(O); w.registry.rehome(m,b.id); w.world_order(AWAY[2:].format(**names),"the reader")
        elif t[0] in "<>":
            who=t[2:]; man=us.stations.holder(O) if who=="off" else us.people.captain; man=man0.setdefault(who,man); to=b.id if t[0]==">" else us.id
            o=(f"send the boat to the X with {man.name}" if t[0]==">" else f"send the boat to the X for {man.name}") if who=="off" else ("send the boat to the X with the captain" if t[0]==">" else "come aboard")
            e=w.submit(o); ref.append("BOAT "+e.text[:90]) if e.kind=="order.rejected" else None
            for _ in range(120):
                w.run(60)
                if str(man.hull)==str(to) and man.aboard and not us.dealings.boat.away: break
            else: ref.append("NEVER THERE "+repr((man.hull,man.where)))
            for f in ("X",) if t[0]==">" and who=="cap" else (): pass
        elif t.startswith("@"):
            e=w.world_order(t[2:],"the reader"); 
            if e.data.get("result")!="done": ref.append(e.text[:160])
        else:
            e=w.submit(t); (ref.append(e.text[:170]) if e.kind=="order.rejected" or say else None)
        w.run(3)
    return w,ref
def st(w):
    out={}
    for hid,h in w.hulls.items():
        for name,a in h.agents.items():
            ag=a.agent; k=f"{h.ship.name}/{name}"
            if ag.released: k+=" (let go)"
            if hasattr(reports,"leaves_of"):
                out[k]=[x[1] for x in reports.leaves_of(a.world.ship,ag)] if ag.leaves is not None or reports._gives_orders(ag) else ("not heard",list(ag.told),[g.said() for g in ag.grants])
            else: out[k]=(list(ag.told),[g.said() for g in ag.grants])
    return out
if __name__=="__main__":
    what,d,*only=sys.argv[1:]; d=Path(d); d.mkdir(exist_ok=True)
    for n in only or SC:
        p=d/f"{n}.json"
        try:
            if what=="make":
                w,ref=play(n); replay.save_to_file(w,p); print(n,st(w),ref,flush=True)
            else:
                w,r=replay.load_report(p,ship_factory); q=d/f"{n}-r.json"; shutil.copy(p,q); v,rr=replay.load_report(q,ship_factory,replay_anyway=True)
                a,b=st(w),st(v); print(n,"SAME" if a==b else "DIFFER",r.how,a,"" if a==b else ("| replay",b),"| said",[x[:140] for x in r.words if "leave" in x.lower() or "lapsed" in x or "no boat" in x],flush=True)
        except Exception: print(n,"ERROR"); traceback.print_exc(limit=-3)
