# ruff: noqa
"""The Lynx at anchor off Falmouth: her captain, a scripted model, gives her officer the deck and a leave and then is silent, or lends the
deck to his book, or is paused. What is her officer told, who has the deck, and does the leave stand? python stand_in.py <silent|paused|lent>"""
import sys
from tests.test_visitor_ashore import at_falmouth
from freesail.agents import Fake, Harness, SamplingPolicy, call, tools
from freesail.agents.agent import captain, officer
from freesail.agents.model import Reply
O="officer of the watch"; n=sys.argv[1]
w,lynx=at_falmouth(); w.world_order('ship "Lynx": intent trade 30 tons of coal from Falmouth to Brest'); P=lambda: SamplingPolicy.in_lockstep(300,"notable","urgent"); seen=[]
def off(last,_):
    if "tool_results" in last: return Reply()
    seen.append((w.clock.tick,str(last.get("reason"))[:200],[str(e.get("text"))[:260] for e in (last.get("log") or []) if any(s in str(e.get("text")) for s in ("aptain","deck","leave","anchor"))][:6]))
    return Reply(calls=(call("stand_by",until="a glass"),))
b=Harness(lynx,officer(P(),world=lynx),Fake([off],loop=True)); b.model_name,b.door="the fake","runner"; b.start()
todo=[["you have the deck"],["tell the officer to set the topsails","you may weigh anchor"]]
def cap(last,_):
    if "tool_results" in last: return Reply()
    return Reply(calls=tuple(call("submit_order",text=x) for x in todo.pop(0))) if todo else Reply()
h=Harness(lynx,captain(P(),world=lynx),Fake([cap],loop=True)); h.model_name,h.door="the fake","runner"; h.start(); w.run(700); t0=w.clock.tick; purse=getattr(getattr(lynx,"purse",None),"pounds",None); m=len(lynx.log); k=len(seen)
def st(): return dict(deck=b.agent.has_deck,leave=[x[1] for x in b.agent.leaves or ()] if hasattr(b.agent,"leaves") else (b.agent.told,[g.said() for g in b.agent.grants]),stand_in=lynx.captain.stand_in,commands=lynx.captain.commands,anchor=lynx.at_anchor,purse=getattr(getattr(lynx,"purse",None),"pounds",None))
print("before",st())
if n=="paused": print(h.door_act("pause","for a rest","the owner") if hasattr(h,"pause") is False else h.pause("the owner's word"))
if n=="lent": print(tools.call(lynx,"captain","hand_over_deck",{}) )
for _ in range(16): w.run(900)
print("four hours on",st())
print("HER LOG",*[(e.tick-t0,str(e.severity).split(".")[-1],e.kind,e.text[:300]) for e in lynx.log[m:] if e.kind.startswith(("agent.deck","agent.paused","agent.stopped","captain.","order.","ship.under","ship.anchor","trade","market","purse"))][:14],sep="\n   ")
print("HER OFFICER",*[(t[0]-t0,)+t[1:] for t in seen[k:] if t[2]][:6],sep="\n   ")
for o in ("weigh anchor","set the topsails"): print(o,"->",str(tools.call(lynx,O,"submit_order",{"text":o}))[:260])
