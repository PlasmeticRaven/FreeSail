# ruff: noqa
"""Our officer aboard the X, where a scripted model is HER captain: is her captain's word leave to him?
python her_captain.py <yes|no|tell|tell_no> <dir>: played, saved, opened by both roads, and he is brought home."""
import sys, shutil
from pathlib import Path
n,d=sys.argv[1],Path(sys.argv[2]); sys.argv=["x"]; d.mkdir(exist_ok=True)
import joined as J
from freesail.agents import Fake, Harness, SamplingPolicy, call, tools
from freesail.agents.agent import captain, officer
from freesail.agents.model import Reply
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import reports
from tests.test_between_hulls import _brig_alongside
w,b,x=_brig_alongside(); us=w.first_hull; O=J.O; man=us.stations.holder(O); todo=[]; say=[]
def mind(last,t):
    if "tool_results" in last or not todo: return Reply()
    return Reply(calls=tuple(call("submit_order",text=o) for o in [todo.pop(0)]))
def hers(last,t):
    if "tool_results" in last: return Reply()
    if x.agents["captain"].agent.question and n in("yes","no"): return Reply(calls=(call("answer",text="Yes, set the royals" if n=="yes" else "No, do not tack ship"),))
    if say: return Reply(calls=(call("submit_order",text=say.pop(0)),))
    return Reply()
def seat(h,st,m): s=Harness(h,st,Fake([m],loop=True),save=lambda *_:None); s.model_name,s.door="the fake","runner"; s.start(); return s
P=SamplingPolicy.in_lockstep(120,"notable","urgent")
s=seat(us,officer(P,world=us),mind); w.submit("you may tack ship"); w.run(3)
w.submit(f"send the boat to the X with {man.name}")
for _ in range(120):
    w.run(60)
    if str(man.hull)==str(b.id) and not us.dealings.boat.away: break
c=seat(x,captain(P,3600,world=x),hers)
name=s.station.name
if n in("yes","no"): todo.append("ask the captain whether I may "+("set the royals" if n=="yes" else "tack ship"))
else: say.append(f"tell the {name} "+("to set the royals" if n=="tell" else "do not tack ship"))
w.run(420)
print(n,"aboard the X as",name,"| X's log:",[(e.kind,e.text[:170]) for e in x.log if e.kind in("agent.said","agent.told","agent.asked","agent.deck") and e.tick>w.clock.tick-430][-4:])
print("   leaves",[v[1] for v in s.agent.leaves or ()])
p=d/f"{n}.json"; replay.save_to_file(w,p); q=d/f"{n}-r.json"; shutil.copy(p,q)
w.submit(f"send the boat to the X for {man.name}")
for _ in range(120):
    w.run(60)
    if str(man.hull)==str(us.id) and not us.dealings.boat.away: break
print("   home as",s.station.name,"| may set the royals",tools.told_order(us,O,"set the royals"),"may tack",tools.told_order(us,O,"tack ship"),"|",w.submit("the officer of the watch").text[-150:])
for f in (p,q):
    v,r=replay.load_report(f,ship_factory,replay_anyway=True); print("  ",r.how,J.st(v),[t[:120] for t in r.words if "part" in t])
