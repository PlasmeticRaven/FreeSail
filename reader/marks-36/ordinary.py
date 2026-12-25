# ruff: noqa
"""The same two games, saved in the ordinary way by the same build: python ordinary.py <dir>"""
import sys
from pathlib import Path
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import captain, officer
from freesail.agents.model import Reply
from freesail.core import replay
from tests.test_between_hulls import _brig_alongside
d=Path(sys.argv[1]); d.mkdir(exist_ok=True)
for n,order in (("a","heave the lead"),("b","heave the log")):
    w,_v,x=_brig_alongside(); us=w.first_hull; todo=[order]
    def act(l,t): return Reply() if "tool_results" in l or not todo else Reply(calls=(call("submit_order",text=todo.pop(0)),))
    P=SamplingPolicy.in_lockstep(30,"urgent")
    for h,m,a in ((us,officer,lambda l,t:Reply()),(x,captain,act)): k=Harness(h,m(P,world=h),Fake([a],loop=True),save=lambda *_:None); k.model_name,k.door="the fake","runner"; k.start()
    w.run(60); replay.save_to_file(w,d/f"{n}.json"); print(n,us.log.digest()[:8],x.log.digest()[:8])
