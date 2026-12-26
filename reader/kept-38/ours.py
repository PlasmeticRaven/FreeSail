# ruff: noqa
"""A French brig struck and taken; our officer, a scripted model, is her prize master, lies hove to by that officer's own order, and the boat fetches the officer aboard us for a while. Is she kept? python ours.py [hours] [minutes after the taking]"""
import sys
from freesail import units
from freesail.agents import Fake, Harness, SamplingPolicy
from freesail.agents.agent import captain, officer
from freesail.agents.model import Reply
from freesail.world import crews
from freesail.world.geo import bearing_and_distance as bd
from tests.test_prizes import _frigate
N=units.NAUTICAL_MILE; hours=int(sys.argv[1]) if len(sys.argv)>1 else 4; wait=int(sys.argv[2]) if len(sys.argv)>2 else 1; O="officer of the watch"
def seat(hull,make): s=Harness(hull,make(SamplingPolicy.in_lockstep(300,"urgent"),world=hull),Fake([Reply()],loop=True),save=lambda *_:None); s.start(); return s
w=_frigate(7); us=w.own; w.submit("set plain sail"); w.submit("heave to")
for o in ('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest','ship "X": intent bound for Brest',f"person: Mr Ward comes aboard as {O}"): w.world_order(o)
x=crews.ship_opened(w,"X")[1]; v=x.vessel; h=seat(x,captain); w.run(5); x.submit("heave to")
for _ in range(40):
    if x.ship.extra.get("hove_to"): break
    w.run(30)
o=seat(us,officer); x.submit("strike the colours"); w.run(65)
def st(t):
    c=x.captain; print(f"  {t:22}",(int(c.seated),int(c.stand_in),"commands" if c.commands else "-"),"left",repr(getattr(c,"left","-")),"hold",repr(c.over_head_order),"|",str(x.readings.value("manoeuvre_in_hand")),f"{bd(w.position,x.position)[1]/N:.1f} miles off {v.speed_kn:.1f} kn","| master",x.people.captain.name,x.people.captain.hull,"| ours",o.agent.state,"visiting" if o.visiting else "", "| stranger",getattr(getattr(c,"_stranger",None),"name",getattr(c,"_stranger",None)),flush=True)
e=w.submit("take possession of her"); print("  ",e.text[:120]); w.run(60*wait); st("taken"); m=x.people.captain
from freesail.agents import tools as T
print("  ",str(T.call(x,"captain","submit_order",{"text":"heave the log"}))[:160]); w.run(300); st("lying")
e=w.submit(f"send the boat to the X for {m.name}"); print("  ",e.text[:150]); 
for _ in range(60):
    w.run(60)
    if str(m.hull)==str(us.id): break
st("our officer aboard us")
from freesail.world.captains import Perception
q=Perception.read(x); c=x.captain; near=c._nearest_enemy(q,6.0); print("   her dealings' nation",x.dealings.ship_nation,"at war with ours:",x.nations.at_war("britain",x.dealings.ship_nation)); print("   who is hostile to her:",{k:near.get(k) for k in ("name","id","nation","estimate_m","colours","hostile","enemy")} if near else None,"| recognised",c.recognised,"| her nation",v.nation,"| role",c.doctrine.name if hasattr(c.doctrine,"name") else c.role,"| wait: why not left lying",repr(c.may_not_lie(q,getattr(c,"left_at",0))))
for i in range(hours*6):
    w.run(600)
    if i in(0,1,2) or i%6==5: st(f"{(i+1)/6:.1f} h")
print("   taken up:",[(e.tick,e.text) for e in x.log if "takes her up" in e.text]); print("   by her rules:",[e.text[:110] for e in x.log if "captain's rule" in e.actor][-5:])
