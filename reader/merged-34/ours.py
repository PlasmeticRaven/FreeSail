# ruff: noqa
"""The other way about: OUR captain, a scripted model, visits the Lynx and lets his station go there; our officer has our deck. What does our log say, and is it so?
python ours.py ["<our captain's intent>"]"""
import sys
from tests.test_visitor_ashore import at_falmouth, _run_until
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import captain, officer
from freesail.agents.model import Reply
w,lynx=at_falmouth(); us=w.own; P=lambda: SamplingPolicy.in_lockstep(300,"notable","urgent"); him=us.people.captain; seen=[]
if len(sys.argv)>1: print(w.world_order(f"captain: intent {sys.argv[1]}").text)
def off(l,_):
    if "tool_results" in l: return Reply()
    seen.append((w.clock.tick,str(l.get("reason"))[:230])); return Reply(calls=(call("stand_by",until="a glass"),))
b=Harness(us,officer(P(),world=us),Fake([off],loop=True)); b.model_name,b.door="the fake","runner"; b.start()
todo=[["you have the deck"]]
def cap(l,_):
    if "tool_results" in l: return Reply()
    return Reply(calls=tuple(call("submit_order",text=x) for x in todo.pop(0))) if todo else Reply(calls=(call("stand_by",until="eight bells"),))
h=Harness(us,captain(P(),world=us),Fake([cap],loop=True)); h.model_name,h.door="the fake","runner"; h.start()
w.run(400); print(w.submit(f"send the boat to the Lynx with {him.name}").text[:200])
try: _run_until(w,lambda: str(him.hull)==lynx.id and not us.dealings.boat.away,2.0)
except AssertionError: print([(e.tick,e.kind,e.text[:200]) for e in us.log if "boat" in e.text or e.kind=="order.rejected"][:9]); raise SystemExit
c=getattr(us,"captain",None); print("he is",h.station.name,"| our rules' captain",c is not None and dict(active=c.active,intent=getattr(c.intent,"words",None),seated=c.seated))
n,m,t0=len(us.log),len(lynx.log),w.clock.tick; h.door_act("stand_down","to rest","its own word"); w.run(3600)
c=getattr(us,"captain",None)
print("OURS",[(e.tick-t0,e.kind,e.text[:260]) for e in list(us.log)[n:] if e.kind.startswith(("agent.st","agent.deck","captain"))][:6])
print("LYNX",[(e.tick-t0,e.text[:200]) for e in list(lynx.log)[m:] if e.kind=="agent.stopped"])
print("commands her:",c is not None and c.commands,"orders by the rules' captain in the hour",sum(e.actor.startswith("captain's rule") for e in list(us.log)[n:]),"| our officer",[(t-t0,r) for t,r in seen if t>=t0][:4],"deck",b.agent.has_deck)
