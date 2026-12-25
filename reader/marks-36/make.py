# ruff: noqa
"""Saves of a captain who has his station, and of one who has not, by whatever build is on the path: python make.py <dir> [scene ...]"""
import sys, traceback
from pathlib import Path
from freesail.agents import Fake, Harness, SamplingPolicy
from freesail.agents import tools as T
from freesail.agents.agent import captain, officer
from freesail.agents.model import Reply
from freesail.core import replay
d=Path(sys.argv[1]); d.mkdir(exist_ok=True)
def seat(h,make):
    s=Harness(h,make(SamplingPolicy.in_lockstep(300,"urgent"),world=h),Fake([Reply()],loop=True),save=lambda *_:None); s.model_name,s.door="the fake","runner"; s.start(); return s
def until(w,c,hours=2.0):
    for _ in range(int(hours*60)):
        if c(): return
        w.run(60)
    raise AssertionError("never")
def brig():
    from tests.test_between_hulls import _brig_alongside
    w,_v,x=_brig_alongside(); return w,w.hulls["the ship"] if "the ship" in w.hulls else w.first_hull,x
def over(w,frm,to,man,name):  # by the boat of `frm`
    e=frm.submit(f"send the boat to the {name} with the captain"); assert e.kind!="order.rejected",e.text
    until(w,lambda: str(man.hull)==str(to.id) and not frm.dealings.boat.away)
def x_visits(after=None,before=None):
    w,us,x=brig(); h=seat(x,captain); w.run(5)
    if before: before(h)
    over(w,x,us,x.people.captain,"Amazon")
    if after: after(h); w.run(5)
    return w
def prize(player=False):
    from tests.test_prizes import _frigate
    w=_frigate(7); w.submit("set plain sail"); w.submit("heave to")
    for o in ('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest','ship "X": intent bound for Brest'): w.world_order(o)
    w.run(61); w.world_order('ship "X": order heave to for a watch'); w.run(120); w.world_order('ship "X": order strike the colours'); w.run(5)
    w.world_order("person: Mr Ward comes aboard as officer of the watch")
    if player:
        from freesail.agents.seat import seat_player
        h=seat_player(w,"officer of the watch")
    else: h=seat(w.own,officer)
    e=w.submit("take possession of her"); assert e.kind!="order.rejected",e.text; w.run(60)
    x=next(v.crew for v in w.vessels.vessels if v.name=="X"); return w,x,h
def down(h): h.door_act("stand_down","to rest","its own word")
def back(w,x,h):
    e=x.submit("send the boat to the Amazon with the captain"); assert e.kind!="order.rejected",e.text
    until(w,lambda: str(x.people.captain.hull)==str(w.first_hull.id) and not x.dealings.boat.away)
def again(h,by="act"):  # let go, and taken again, as a door of that build does it
    down(h); h.world.run(5) if hasattr(h.world,"run") else None
    h.reseat(Fake([Reply()],loop=True),identity="another",door="runner"); h.save_fn=lambda *_:None
def reseated(fetch=False,after=None):
    w,us,x=brig(); h=seat(x,captain); w.run(5); again(h); w.run(5); man=x.people.captain
    if fetch:
        e=us.submit(f"send the boat to the X for {man.name}"); assert e.kind!="order.rejected",e.text
        until(w,lambda: str(man.hull)==str(us.id) and not us.dealings.boat.away)
    if after: after(h); w.run(5)
    return w
def both():  # our captain let go aboard the X; hers, let go and seated again aboard her
    w,us,x=brig(); h=seat(us,captain); k=seat(x,captain); w.run(5); over(w,us,x,us.people.captain,"X"); down(h); again(k); w.run(5); return w
def visit_again():  # let go on the visit, and taken again there
    return x_visits(again)
def own(after=None):
    w,us,x=brig(); h=seat(us,captain); w.run(5); over(w,us,x,us.people.captain,"X")
    if after: after(h); w.run(5)
    return w
def boat():
    w,us,x=brig(); h=seat(x,captain); w.run(5); x.submit("send the boat to the Amazon with the captain")
    until(w,lambda: x.people.captain.where=="boat"); return w
def pz(after=None,visit=False,player=False):
    w,x,h=prize(player)
    if visit: back(w,x,h)
    if after: after(h); w.run(5)
    return w
def fetched(after=None,order=False):  # our own boat brings the prize's captain back to us
    w,x,h=prize(); us=w.first_hull
    if order: print('  ',str(T.call(x,'captain','submit_order',{'text':'heave the lead'}))[:120],'deck',h.agent.has_deck,'seated',x.captain.seated); w.run(30)
    man=x.people.captain; e=us.submit(f"send the boat to the X for {man.name}"); assert e.kind!="order.rejected",e.text
    until(w,lambda: str(man.hull)==str(us.id) and not us.dealings.boat.away)
    if after: after(h); w.run(5)
    return w
def aboard(f):
    w,us,x=brig(); h=seat(x,captain); w.run(5); f and f(h); w.run(5); return w
SC=dict(held=lambda:aboard(None),paused=lambda:aboard(lambda h:h.pause("a test")),visit_kept=x_visits,visit_paused=lambda:x_visits(lambda h:h.pause("a test")),visit_paused_before=lambda:x_visits(None,None),
 visit_lent=lambda:x_visits(None,lambda h:T.call(h.world,"captain","hand_over",{"note":"to sleep"})),visit_down=lambda:x_visits(down),in_the_boat=boat,own_visit=own,own_down=lambda:own(down),
 prize_kept=pz,prize_paused=lambda:pz(lambda h:h.pause("a test")),prize_visits=lambda:pz(None,True),prize_visits_down=lambda:pz(down,True),prize_down=lambda:pz(down),prize_fetched=fetched,prize_fetched_down=lambda:fetched(down),prize_ordered_fetched=lambda:fetched(None,True),prize_ordered_fetched_down=lambda:fetched(down,True),reseated=reseated,reseated_fetched=lambda:reseated(True),reseated_down=lambda:reseated(False,down),both=both,visit_again=visit_again,prize_player=lambda:pz(None,False,True))
for n in sys.argv[2:] or SC:
    try:
        w=SC[n](); replay.save_to_file(w,d/f"{n}.json"); print(n,"made at",w.clock.tick,[(h.ship.name,sorted((k,a.agent.state) for k,a in h.agents.items())) for h in w.hulls.values()],flush=True)
    except Exception as e: print(n,"NOT MADE",type(e).__name__,str(e)[:200],flush=True)
