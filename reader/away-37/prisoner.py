# ruff: noqa
"""A ship with a model captain strikes and is taken; that captain is brought aboard us. Who has her, by her marks, and what happens as he is paused, let go; our master a model or not.
python prisoner.py <rules|model|player> <hours>"""
import sys
from pathlib import Path
from freesail.agents import Fake, Harness, SamplingPolicy
from freesail.agents.agent import captain, officer
from freesail.agents.model import Reply
from freesail.world.movement import own_post
from tests.test_prizes import _frigate
who,hours=sys.argv[1],float(sys.argv[2]); O="officer of the watch"
def seat(h,make): s=Harness(h,make(SamplingPolicy.in_lockstep(300,"urgent"),10**6,world=h),Fake([Reply()],loop=True),save=lambda *_:None); s.model_name,s.door="the fake","runner"; s.start(); return s
w=_frigate(7); us=w.own; w.submit("set plain sail"); w.submit("heave to")
for o in ('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest','ship "X": intent bound for Brest'): w.world_order(o)
w.run(61); w.world_order('ship "X": order heave to for a watch'); w.run(60); x=next(v.crew for v in w.vessels.vessels if v.name=="X"); h=seat(x,captain); w.run(60); e=x.submit("strike the colours"); print("STRIKES",e.kind,e.text[:80]); w.run(65)
man=x.people.captain; w.world_order(f"person: Mr Ward comes aboard as {O}"); m=None
if who=="model": m=seat(us,officer)
if who=="player":
    from freesail.agents.seat import seat_player
    m=seat_player(w,O)
def st(t):
    c=x.captain; print(f"{t:18}",tuple(int(b) for b in (c.seated,c.stand_in,c.station_paused)),"commands" if c.commands else "-",c.state,getattr(c.intent,"words",None),"| he:",h.station.name[:44],h.agent.state,man.hull,man.where,"post",(lambda p:(p[0],p[1].name))(own_post(h)),"| X:",sorted((n,a.agent.state) for n,a in x.agents.items()),"holder",getattr(x.stations.holder("captain"),"name",None),flush=True)
st("struck"); e=w.submit("take possession of her"); print(e.kind,e.text[:120]); w.run(60); st("taken")
if str(man.hull)!=str(us.id):
    from freesail.world import movement
    movement.put_aboard(w,man,us,"quarterdeck"); w.run(5); st("he is aboard us")
h.pause("a test"); w.run(5); st("he is paused")
w.run(int(hours*3600)); st("later")
h.stand_down("enough",by="its own word"); w.run(5); st("he is let go")
w.run(3600); st("an hour on")
