# ruff: noqa
"""The officer orders a cast and waits for it; the captain orders an anchor. When is the officer told, and in what words?
python officer_cast.py <until words> <order of the captain>"""
import sys
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import officer
from freesail.agents.model import Reply
until,cap=sys.argv[1:3]
sc=Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=0.0,wind_speed_kn=10.0,gustiness=0.0,variability=0.0,position=dict(lat_deg=50.105,lon_deg=-5.035),region="channel-west",ship_heading_deg=100.0,ship_speed_kn=3.0)
w=make_world(7,"data/ships/merchant-brig.yaml",sc); turns=[]; deck=[]
def act(last,_):
    if "tool_results" in last: 
        for r in last["tool_results"]: 
            if len(turns)<=1: print("  result",str(r)[:260])
        return Reply()
    log=[(e.get("kind"),str(e.get("severity")),str(e.get("text"))) for e in (last.get("log") or [])]
    turns.append((w.clock.tick,str(last.get("reason"))[:160],[x[1:] for x in log if "lead" in x[2] or "log" in x[2].split() or x[0]=="sounding" or "anchor" in x[2]][:6]))
    if not deck: return Reply(calls=(call("stand_by",until="an order"),))
    if deck==[1]:
        deck.append(2); return Reply(calls=(call("submit_order",text="heave the lead"),call("stand_by",until=until)))
    return Reply(calls=(call("stand_by",until="four bells"),))
h=Harness(w,officer(SamplingPolicy.in_lockstep(300,"notable","urgent"),world=w),Fake([act],loop=True),save=lambda *_:None); h.model_name,h.door="the fake","runner"; h.start(); 
w.run(5); print(w.submit('you have the deck').text); deck.append(1); w.submit('brace sharp up'); w.run(60); print([(e.tick,e.kind,e.text[:200]) for e in w.log if e.actor and "brace" not in e.text][-8:]); e=w.submit(cap); print("captain:",cap,"->",e.kind,e.text[:120],"at",w.clock.tick); 
for _ in range(80): w.run(60)
for t in turns[:7]: print("  turn",t)
print("LOG",[(e.tick,e.kind,e.text[:110]) for e in w.log if e.kind in("work.belayed","sounding","ship.anchored")])
