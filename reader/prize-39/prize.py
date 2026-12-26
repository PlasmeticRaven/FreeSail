# ruff: noqa
"""A French brig left lying by her captain, a scripted model, who is aboard us. She strikes; we take possession, with nobody of ours a model. Who has her after, and where does she go? python prize.py <away|home|prisoner> [hours]
away: struck, her captain comes aboard us, and then she is taken; home: the same captain is in her as she is taken (for comparison); prisoner: taken first, and then her captain brought aboard us by our own order"""
import sys
from freesail import units
from freesail.agents import Fake, Harness, SamplingPolicy
from freesail.agents.agent import captain
from freesail.agents.model import Reply
from freesail.world import movement
from freesail.world.geo import bearing_and_distance as bd
from tests.test_prizes import _frigate
N=units.NAUTICAL_MILE; hours=int(sys.argv[2]) if len(sys.argv)>2 else 6
w=_frigate(7); us=w.own; w.submit("set plain sail"); w.submit("heave to")
for o in ('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest','ship "X": intent bound for Brest'): w.world_order(o)
from freesail.world import crews
x=crews.ship_opened(w,"X")[1]; v=x.vessel
h=Harness(x,captain(SamplingPolicy.in_lockstep(300,"urgent"),world=x),Fake([Reply()],loop=True),save=lambda *_:None); h.start(); man=x.people.captain
w.run(5); print("  ",x.submit("heave to").text[:80])
for _ in range(40):
    if x.ship.extra.get("hove_to"): break
    w.run(30)
def st(t):
    c=x.captain; print(f"  {t:22}",(int(c.seated),int(c.stand_in),"commands" if c.commands else "-"),"left",repr(getattr(c,"left","-")),"hold",repr(c.over_head_order),"intent",getattr(c.intent,"words",None),"|","hove to" if x.ship.extra.get("hove_to") else str(x.readings.value("manoeuvre_in_hand") or "under way"),f"{bd(w.position,x.position)[1]/N:.1f} miles off {v.speed_kn:.1f} kn","| he:",man.hull,man.where,h.agent.state,"| master",getattr(x.people.captain,"name",None),flush=True)
st("before"); print("  ",x.submit("strike the colours").text[:80]); w.run(65); st("struck")
if sys.argv[1]=="away": movement.put_aboard(w,man,us); w.run(60); st("he comes aboard us")
e=w.submit("take possession of her"); print("  ",e.kind,e.text[:200]); w.run(60); st("taken")
if sys.argv[1] in ("prisoner","fetched"):
    if sys.argv[1]=="fetched": e=w.submit(f"send the boat to the X for {man.name}"); print("  ",e.kind,e.text[:200]); e=w.world_order("person: Mr Bradley comes aboard the Amazon") if "rejected" in e.kind else e
    else: e=w.submit("take the prisoners aboard"); print("  ",e.kind,e.text[:200])
    for i in range(60):
        w.run(60)
        if str(man.hull)==str(us.id): break
    st("he is brought aboard us")
    if len(sys.argv)>3: from freesail.core import replay; from pathlib import Path; w.run(60); Path(sys.argv[3]).parent.mkdir(exist_ok=True); replay.save_to_file(w,Path(sys.argv[3]))
w.submit("fill away"); w.run(300); w.submit("steer south")
for i in range(hours):
    w.run(3600)
    if i%6==5 or i==hours-1: st(f"{i+1} h")
print("  ",[f"{e.actor}: {e.text[:120]}" for e in x.log if "rule" in e.actor or "takes her up" in e.text][-6:])
print("   taken up:",[(e.tick,e.text) for e in x.log if "takes her up" in e.text], "he will be told:",getattr(x.captain,"taken_up",None))
print("   voyage ended",x.captain.intent.done,"state",x.captain.state,"anchored",bool(x.at_anchor),"at %.3f %.3f"%(x.position.lat_deg,x.position.lon_deg),"orders by the rules' captain",sum(e.actor.startswith("captain's rule") for e in x.log))
