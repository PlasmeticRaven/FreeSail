# ruff: noqa
"""The leave where it meets the wait's end, the hands too few, the stand-in and the sleep. python meet.py <wait|hands|standin|sleep>"""
import sys
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.agents import Fake, Harness, SamplingPolicy, call, tools
from freesail.agents.agent import captain, officer
from freesail.agents.model import Reply
from freesail.world import reports
O="officer of the watch"; n=sys.argv[1]
def world(ship="data/ships/merchant-brig.yaml",hour=10,intent=None):
    sc=Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=0.0,wind_speed_kn=10.0,gustiness=0.0,variability=0.0,position=dict(lat_deg=49.6,lon_deg=-5.6),region="channel-west",ship_heading_deg=100.0,ship_speed_kn=3.0)
    if intent: sc.intent=intent
    return make_world(7,ship,sc)
P=lambda: SamplingPolicy.in_lockstep(300,"notable","urgent")
def seat(w,st,act): h=Harness(w,st,Fake([act],loop=True),save=lambda *_:None); h.model_name,h.door="the fake","runner"; h.start(); return h
leaves=lambda h:[x[1] for x in reports.leaves_of(h.world.ship,h.agent)] if hasattr(reports,"leaves_of") else (list(h.agent.told),[g.said() for g in h.agent.grants])
def ask(w,t): return str(tools.call(w,O,"submit_order",{"text":t}))[:330]
if n=="wait":
    w=world(); seen=[]; asked=[]
    def act(last,_):
        if "tool_results" in last:
            asked.append([str(r.get("result"))[:260] for r in last["tool_results"]]); return Reply()
        seen.append((w.clock.tick,str(last.get("reason"))[:120],[str(x)[:260] for x in (last.get("notices") or [])][:3]))
        return Reply(calls=(call("stand_by",until=sys.argv[2]),)) if len(seen)==2 else Reply(calls=(call("stand_by",until="a glass"),)) if len(seen)!=1 else Reply()
    h=seat(w,officer(P(),world=w),act); w.run(5); w.submit("you may tack ship"); w.submit("tell the officer to set the royals"); w.run(3*3600)
    print(*seen[:8],sep="\n"); print(asked[:3]); print("leaves",leaves(h),"->",ask(w,"set the royals"))
if n=="hands":
    w=world(); h=seat(w,officer(P(),world=w),lambda l,_:Reply()); w.run(3)
    for o in ("you may set plain sail","tell the officer to set the fore topsail, and then the royals","you may tack ship"): print(o,"->",w.submit(o).text[:200])
    print("leaves",leaves(h))
    for o in ("set the fore topsail","set the royals","tack ship","wear ship","set plain sail"): print("HE ORDERS",o,"->",ask(w,o))
    w.run(120); print("told since",[str(x)[:200] for x in h.agent.notices][-4:],"leaves",leaves(h))
if n=="sleep":
    import itertools
    for words in ("you may tack ship until I come up","tell the officer to tack ship at need until I come on deck","tell the officer: while I am below you may set the royals","you may tack ship"):
        for how in ("own word","called"):
            w=world("data/ships/frigate-36.yaml",hour=20); h=seat(w,officer(P(),world=w),lambda l,_:Reply(calls=(call("stand_by",until="a glass"),)) if "tool_results" not in l else Reply()); w.run(3)
            r=w.submit(words); w.submit("you have the deck"); a=leaves(h); b1=w.submit("go below").text[:80]; w.run(60); b2=w.submit("sleep").text[:120]; w.run(1800); b=leaves(h); m=len(w.log)
            if how=="called": c=ask(w,"call the captain"); w.run(120)
            else: c=w.submit("wake").text[:80]; w.run(60); c+=" / "+w.submit("come on deck").text[:80]; w.run(60)
            print(repr(words),"|",how,"| given",r.kind,r.text[:150],"|",a,"| asleep",b,"| he is",w.people.captain.where,"| after",leaves(h),"| said",[e.text[:130] for e in w.log[m:] if e.kind in("captain.on_deck","agent.deck") or "leave" in e.text.lower() or "came on deck" in e.text][:4],"|",b2,"|",c[:140],flush=True)
if n=="behind":
    w=world("data/ships/frigate-36.yaml"); h=seat(w,officer(P(),world=w),lambda l,_:Reply()); w.run(3)
    for o in ("tell the officer to set the fore topsail","you may furl the fore topsail","you may heave to"): w.submit(o)
    print("leaves",leaves(h)); 
    for o in ("set the fore topsail","furl the fore topsail","heave to"): print("HE ORDERS",o,"->",ask(w,o))
    w.submit("tell the officer do not heave to"); print("then forbidden",leaves(h),"|",ask(w,"heave to"))
