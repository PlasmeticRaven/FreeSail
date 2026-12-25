# ruff: noqa
"""The captain's answer to his officer's question, the player's at the captain's seat (P) or a scripted
model captain's (M), on an older build; then opened by both roads."""
import sys
from pathlib import Path
from freesail.agents.agent import captain, officer
from freesail.agents.model import Reply
from freesail.agents.seat import seat_player
from freesail.agents import Fake, Harness, SamplingPolicy
from freesail.core import replay
from freesail.api.session import ship_factory
import officer_scenes as X
SC={"P_no":("P","you may tack ship","No, do not tack ship"),"P_no_told":("P","tell the officer to tack ship","No, do not tack ship"),
"P_yes":("P","you may wear ship","Yes, set the royals"),"P_yes_alone":("P",None,"Yes, set the royals"),
"M_no":("M","you may tack ship","No, do not tack ship"),"M_no_told":("M","tell the officer to tack ship","No, do not tack ship")}
def play(n):
    from tests.test_knowledge import world_at
    who,first,ans=SC[n]; w=world_at(); m=X.Mind(); X.seat(w,officer,m)
    if first: w.submit(first)
    w.run(5); m.todo=["ask the captain whether I may tack ship"]
    if who=="P": c=seat_player(w,"captain")
    else:
        def cap(last,turns):
            if "tool_results" in last or not w.agents["captain"].agent.question: return Reply()
            return Reply(calls=(X.call("answer",text=ans),))
        c=X.seat(w,lambda p,**k: captain(p,3600,**k),cap)
    for _ in range(80):
        w.run(10)
        if who=="P" and c.agent.question: c.answer(ans); break
        if who=="M" and [e for e in w.log if e.kind=="agent.said" and (e.data or {}).get("to")]: break
    w.run(5)
    return w
SC={k:v for k,v in SC.items() if v[0]=="M"}  # the player cannot be seated as captain
what,d=sys.argv[1:]; d=Path(d); d.mkdir(exist_ok=True)
if what=="none": SC={}
if what=="make":
    for n in SC:
        w=play(n); replay.save_to_file(w,d/f"{n}.json"); print(n,X.stands(w),[(e.kind,e.data.get("to"),e.text[:90]) for e in w.log if e.kind in("agent.answered","agent.said")][-2:])
elif what=="load":
    X.SCENES=SC; sys.argv=["","load",str(d)]
    import shutil
    for n in SC:
        w,r=replay.load_report(d/f"{n}.json",ship_factory); q=d/f"{n}-r.json"; shutil.copy(d/f"{n}.json",q); v,rr=replay.load_report(q,ship_factory,replay_anyway=True)
        print(n,"same" if X.stands(w)==X.stands(v) else "DIFFER",r.how,X.stands(w),rr.how,X.stands(v),[x[:95] for x in r.words if "lapsed" in x])
