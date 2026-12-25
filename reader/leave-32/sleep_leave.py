# ruff: noqa
"""The player's captain gives his officer the deck and a leave "until I come up", sleeps below, and comes up of his own will, or is called: the leave,
and the same by both roads of a save made asleep and awake. python sleep_leave.py <own|called> <dir>"""
import sys, shutil
from pathlib import Path
from tests.test_stays_below import _player_asleep, _an_officer_has_the_deck
from freesail.agents import tools
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import reports
O="officer of the watch"; how,d=sys.argv[1],Path(sys.argv[2]); d.mkdir(exist_ok=True)
todo=[]
def mind(last,_):
    from freesail.agents import call
    from freesail.agents.model import Reply
    return Reply() if "tool_results" in last or not todo else Reply(calls=(call("submit_order",text=todo.pop(0)),))
def before(w):
    from freesail.agents import Fake, Harness, SamplingPolicy
    from freesail.agents.agent import officer
    h=Harness(w,officer(SamplingPolicy.in_lockstep(300,"notable","urgent"),world=w),Fake([mind],loop=True),save=lambda *_:None); h.model_name,h.door="the fake","runner"; h.start(); w.submit("you have the deck"); print(w.submit("you may tack ship until I come up").text[:120]); print(w.submit("tell the officer to set the royals").text[:160])
L=lambda w:[x[1] for x in reports.leaves_of(w.ship,w.agents[O].agent)]
w,me,told=_player_asleep("frigate-36",before=before,bed="gone below first"); w.run(900)
def roads(n):
    p,q=d/f"{how}-{n}.json",d/f"{how}-{n}-r.json"; replay.save_to_file(w,p); shutil.copy(p,q)
    for f in (p,q):
        v,r=replay.load_report(f,ship_factory); print("  ",n,r.how,L(v),"asleep",v.people.captain.needs.asleep,v.people.captain.where,v.log.digest()==w.log.digest())
print("asleep",me.needs.asleep,L(w)); roads("asleep")
if how=="called":
    todo.append("send for the captain"); w.run(600)
else:
    for _ in range(12*6):
        w.run(600)
        if not me.needs.asleep: break
    w.run(60); print("woke",told[-1:],me.where); print(w.submit("come on deck").text)
w.run(60); print("up:",me.where,L(w),"may tack",tools.told_order(w,O,"tack ship")); roads("up")
w.submit("tell the officer do not tack ship"); print("forbidden:",L(w)); roads("forbidden")
