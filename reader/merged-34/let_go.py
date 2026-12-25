# ruff: noqa
"""Carried fault 391 with officers: the Lynx's captain, a scripted model, gives her officer the deck and leave, comes aboard us, and lets
his station go here. Our officer has our deck, and a leave of ours. What is each officer told, and what is done? python let_go.py <us|home>"""
import sys
from tests.test_visitor_ashore import at_falmouth, _run_until
from freesail.agents import Fake, Harness, SamplingPolicy, call, tools
from freesail.agents.agent import captain, officer
from freesail.agents.model import Reply
from freesail.world import reports
O="officer of the watch"; where=sys.argv[1]
if where=="no intent":  # a Lynx given no intent: does anybody command her when he lets go?
    import inspect, tests.test_visitor_ashore as TV
    src="\n".join(l for l in inspect.getsource(TV.at_falmouth).splitlines() if "intent bound" not in l); exec(src,TV.__dict__); at_falmouth=TV.at_falmouth
w,lynx=at_falmouth(); us=w.own; P=lambda: SamplingPolicy.in_lockstep(300,"notable","urgent"); him=lynx.people.captain
seen={"us":[],"lynx":[]}
def off(k):
    def act(last,_):
        if "tool_results" in last: return Reply()
        seen[k].append((w.clock.tick,str(last.get("reason"))[:110],[str(e.get("text"))[:230] for e in (last.get("log") or []) if any(s in str(e.get("text")) for s in ("captain","Captain","deck","leave","word"))][:9],[str(x)[:200] for x in (last.get("notices") or [])][:4]))
        return Reply()
    return act
a=Harness(us,officer(P(),world=us),Fake([off("us")],loop=True)); a.model_name,a.door="the fake","runner"; a.start()
b=Harness(lynx,officer(P(),world=lynx),Fake([off("lynx")],loop=True)); b.model_name,b.door="the fake","runner"; b.start()
w.submit("you have the deck"); w.submit("tell the officer to set the royals")
todo=[["you have the deck"],["tell the officer to set the topsails"],["send the boat to the Amazon with the captain"]]
def cap(last,_):
    if "tool_results" in last: return Reply()
    if todo: return Reply(calls=tuple(call("submit_order",text=x) for x in todo.pop(0)))
    return Reply(calls=(call("stand_by",until="eight bells"),))
h=Harness(lynx,captain(P(),world=lynx),Fake([cap],loop=True)); h.model_name,h.door="the fake","runner"; h.start()
_run_until(w,lambda: str(him.hull)==us.id and not lynx.dealings.boat.away,2.0)
def st(): return dict(lynx_deck=b.agent.has_deck,lynx_leave=[x[1] for x in b.agent.leaves or ()],our_deck=a.agent.has_deck,our_leave=[x[1] for x in a.agent.leaves or ()],rule=lynx.captain.commands,rstate=lynx.captain.state,him=(him.hull,him.where),station=h.station.name,anchor=lynx.at_anchor)
print(w.clock.tick,"aboard us",st())
if where=="home": w.world_order(f"person: {him.name} comes aboard the Lynx")
t0=w.clock.tick; n=(len(us.log),len(lynx.log)); marks={k:len(v) for k,v in seen.items()}
h.door_act("stand_down","to rest","its own word"); print("LET GO",t0,st())
for i in range(12): w.run(300)
print("AN HOUR ON",st())
for k,l,m in(("OURS",us,n[0]),("LYNX",lynx,n[1])): print(k,*[(e.tick-t0,str(e.severity).split(".")[-1],e.kind,e.actor,e.text[:170]) for e in l.log[m:] if e.kind.startswith(("agent.","captain","order","crew","ship.under","ship.w")) and "sampled" not in e.text][:22],sep="\n    ")
for k in seen: print("OFFICER",k,*[(t[0]-t0,)+t[1:] for t in seen[k][marks[k]:] if t[2] or t[3]][:7],sep="\n    ")
import shutil,tempfile
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
d=Path(tempfile.mkdtemp()); p,q=d/"a.json",d/"b.json"; replay.save_to_file(w,p); shutil.copy(p,q)
stopped=lambda g:[(x,[(e.tick-t0,e.severity.value,e.text) for e in g.hulls[i].log if e.kind=="agent.stopped"]) for x,i in (("OURS",us.id),("LYNX",lynx.id))]
print("STOPPED",stopped(w))
for f in (p,q):
    v,r=replay.load_report(f,ship_factory); print("  by",r.how,"the same words, once",stopped(v)==stopped(w),"logs the same",[v.hulls[i].log.digest()==w.hulls[i].log.digest() for i in (us.id,lynx.id)],[x[:90] for x in r.words][:2])
import json
data=json.loads(p.read_text())
for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS): g=replay.replay(data,ship_factory,road=road); print("  road",road,stopped(g)==stopped(w),g.hulls[lynx.id].log.digest()==lynx.log.digest())
print("her captain active",lynx.captain.active,"commands",lynx.captain.commands,"intent",lynx.captain.intent)

for k,hh in (("lynx",lynx),("us",us)): print(k,"set the topsails ->",str(tools.call(hh,O,"submit_order",{"text":"set the topsails"}))[:240])
print("who commands, asked by the lynx's officer:",str(tools.call(lynx,O,"submit_order",{"text":"ask the captain what are your orders"}))[:300])

