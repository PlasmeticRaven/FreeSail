# ruff: noqa
"""Told that the land is close, she stands off, the model leaves and another is seated, and she comes back: is the new one told?"""
from company import start, prize
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import captain
from freesail.agents.model import Reply
from freesail.world.geo import Position
w=start(50.06,-4.965); h=prize(w); sq=w.squadrons.commanded_by(w.players.id); seen=[]
def act(last,_):
    seen.append((w.clock.tick,"We are off Falmouth" in str(last)))
    return Reply() if "tool_results" in last else Reply(calls=(call("stand_by",until="eight bells"),))
m=Harness(h,captain(SamplingPolicy.in_lockstep(600,"notable","urgent"),3600,world=h),Fake([act],loop=True),save=lambda *_:None); m.model_name,m.door="one","runner"; m.start(); w.run(120)
told=lambda:[e.tick for e in h.log if e.kind=="prize.land_close"]
print("first told",told(),"seen by it",[t for t,b in seen if b][:2])
true=h.navigation.account_now(); h.navigation.set_reckoning(Position(49.80,-4.60)); w.run(180)   # by her account well off the land
seen.clear()
h.navigation.set_reckoning(true); w.run(300)
print("the land close a second time, the same model: told",told(),"held",h.captain.held,"in set",h.id in sq.members,"shown it again:",any(b for _,b in seen))
