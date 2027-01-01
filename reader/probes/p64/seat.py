"""V63: a stand-in captain in a consort's launch, and the officer left on her deck, as the sea takes her: what each is told, when woken, and what becomes of the seat. from a tree's root."""
import sys; sys.path[:0]=["."]
from freesail.agents import Harness,Reply,SamplingPolicy
from freesail.agents.agent import captain
from freesail.agents.fake import Fake,call
from freesail.agents.remote import make_station
from tests.test_tow import _with_a_consort
from tests.test_boat_in_a_sea import _sea
w,harpy=_with_a_consort(sea=True); seen=[]
def act(name,first=()):
    todo=list(first)
    def f(last,turns):
        t=str(last); i=t.find("more sea than"); j=t.find("swamped in a")
        seen.append((name,w.clock.tick,"WARNED "+t[max(0,i-30):i+210] if i>=0 else "", "LOST "+t[max(0,j-60):j+120] if j>=0 else ""))
        if "tool_results" in last: return Reply()
        return Reply(calls=(call("submit_order",text=todo.pop(0)),)) if todo else Reply()
    return f
def seat(name,policy,first=(),station=None):
    h=Harness(harpy,captain(policy,world=harpy) if station is None else make_station(harpy,station,policy),Fake([act(name,first)],loop=True)); h.model_name,h.door,h.save_fn=name,"runner",lambda *_:None; h.start(); return h
cap=seat("captain",SamplingPolicy.in_lockstep(300,"urgent"),["go to the launch"])
off=seat("officer",SamplingPolicy.in_lockstep(300,"urgent"),(),"officer of the watch")
w.run(400); boat=w.hulls.get(harpy.dealings.boat.hull); print("launch manned",boat and boat.ship.name,"captain in",harpy.people.captain.where)
_sea(w,"very heavy"); t=w.clock.tick; w.run(900); print("sea set at",t,"lost",harpy.dealings.boat.lost,"his",harpy.people.captain.name,[(p.name,p.dead) for p in harpy.people.people][:3])
for s in seen:
    if s[1]>=t: print("  ",*s)
for n,h in (("captain",cap),("officer",off)): print(n,{k:getattr(h,k,None) for k in ("stopped","done","released","ended","paused","state")}, str(getattr(h,"world",None) and h.world.ship.name))
print(*[(e.tick,e.kind,e.text[:200]) for e in w.log if e.tick>t and ("seat" in e.kind or "station" in e.kind or "agent" in e.kind)][:10],sep="\n  ")
print(*[(e.tick,e.kind,e.text[:200]) for e in harpy.log if e.tick>t],sep="\n  ")
