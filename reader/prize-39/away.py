# ruff: noqa
"""A captain leaves his ship as his own order has her, and is away a day: python away.py <hove|anchor|trade|south|canvas> <hours>"""
import sys
import tests.test_captain_away as A
from freesail import units
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import captain
from freesail.agents.model import Reply
from freesail.world.geo import bearing_and_distance as bd
from tests.test_between_hulls import _run_until
way,hours=sys.argv[1],float(sys.argv[2]); N=units.NAUTICAL_MILE
if way in("anchor","trade"):
    from tests.test_visitor_ashore import at_falmouth
    w,x=at_falmouth()
    if way=="trade": print(w.world_order('ship "Lynx": intent trade 20 tons of tin from Falmouth to Brest').text[:120]); x.purse.receive(6000.0,"the owner","for the voyage",w.clock.tick)
    sent=[Reply(calls=[call("submit_order",text="send the boat to the Amazon with the captain")])]
    h=Harness(x,captain(SamplingPolicy.in_lockstep(300,"notable","urgent"),world=x),Fake([lambda l,t: sent.pop() if sent else A.BELLS],loop=True)); h.save_fn=lambda *_:None; h.start(); him=x.people.captain
    _run_until(w,lambda: str(him.hull)==w.own.id and not x.dealings.boat.away,2.0)
else:
    boat=[]
    if way=="canvas":  # she has way on her as the boat pulls back: is the boat left behind?
        real=A._run_until; A._run_until=lambda w,c,hrs: real(w,lambda: str(w.vessels.find("X").crew.people.captain.hull)==w.own.id,2.0)
    w,x,h=A._his_ship_and_he_away(*dict(hove=("heave to",),south=("steer south",),canvas=("set plain sail","steer south"))[way])
c=x.captain; at=x.position; pu=lambda:(x.readings.value("purse") or {}).get("pounds"); n=len(x.log)
print(way,"away from",w.clock.tick,"marks",(c.seated,c.stand_in,c.commands),"boat away",x.dealings.boat.away,"purse",pu(),"hove to",x.ship.extra.get("hove_to") is not None)
for i in range(int(hours)):
    w.run(3600)
    if i in (0,1,3,7,11,17,23) or i==int(hours)-1:
        print(f"  {i+1:2} h {bd(at,x.position)[1]/N:.1f} miles off where he left her",(c.seated,c.stand_in,c.commands),c.state,"hove to",x.ship.extra.get("hove_to") is not None,"anchor",x.at_anchor,"boat away",x.dealings.boat.away,"purse",pu(),"done",c.intent.done,"orders",sum(e.actor.startswith("captain's rule") for e in list(x.log)[n:]),"aground",bool(x.ship.extra.get("aground")),flush=True)
print("  his rules' orders:",list(dict.fromkeys(e.text[:80] for e in list(x.log)[n:] if e.actor.startswith("captain's rule")))[:7])
print("  log:",[e.text[:150] for e in x.log if "takes her up" in e.text])
w.world_order(f"person: {x.people.captain.name} comes aboard the {x.ship.name}"); print("  told:",[n for n in h.agent.notices if "took her" in n]); print("  home:",(c.seated,c.stand_in,c.commands),"deck",h.agent.has_deck,"visiting",h.visiting)
