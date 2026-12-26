# ruff: noqa
"""A ship left lying by her captain, who is aboard us. python keep.py <scene> ...
near26a|near26b: 26 hours, kept awake, on each tack. taken: we take her, no model of ours aboard her. takenm: a model of ours her prize master. boat: he goes home in our boat, minute by minute.
director: hove to by the director's order as he goes. home: a word in her book and one lent deck; taken up; home. silent: silent aboard us; taken up; home."""
import sys
import tests.test_captain_away as A
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
from freesail.world import prizes
N=units.NAUTICAL_MILE
def st(w,x,h,t):
    c=x.captain; print(f"  {t:26}",f"{(w.clock.tick-t0)/3600:5.2f} h",(int(c.seated),int(c.stand_in),"commands" if c.commands else "-"),"left",repr(c.left),"hold",repr(c.over_head_order),c.state,"hove to" if x.ship.extra.get("hove_to") else "under way","anchored" if x.at_anchor else "",f"{bd(w.position,x.position)[1]/N:.1f} miles from us, {x.vessel.speed_kn:.1f} kn",h.agent.state,"deck" if h.agent.deck else "no deck",x.people.captain.where,x.people.captain.hull,flush=True)
def ups(x): return [e.text[:230] for e in x.log if "he takes her up" in e.text]
for s in sys.argv[1:]:
    print("==",s)
    try:
        if s.startswith("near26"):
            w,x,h=A._his_ship_and_he_away(*(("heave to",) if s[-1]=="a" else ("steer south","heave to"))); t0=w.clock.tick; w.scenario.crewed={"range_nm":200.0}
            for i in range(26):
                w.run(3600)
                if i in(5,13,19,25) or not x.ship.extra.get("hove_to"): st(w,x,h,"")
            print(ups(x))
        if s.startswith("taken"):
            w,x,h=A._his_ship_and_he_away("heave to"); t0=w.clock.tick; st(w,x,h,"away")
            if s=="takenm":
                from tests.test_ship_lost_in_the_replay import _held_by
                o=_held_by(w,"officer of the watch","our officer")
            prizes._put_master(w,w.stations.holder("officer of the watch"),w.own,x,{}); st(w,x,h,"ours")
            if s=="takenm": print("   our officer's notices",[n[:200] for n in o.agent.notices])
            for k in range(6): w.run(1800); st(w,x,h,"")
            print("   ",[e.text[:110] for e in list(x.log)[-6:]],ups(x))
        if s=="boat":
            w,x,h=A._his_ship_and_he_away("heave to"); t0=w.clock.tick; w.run(1200); st(w,x,h,"away")
            e=w.submit(f"send the boat to the X with {x.people.captain.name}"); print("   ",e.kind,e.text[:160]); last=None
            for i in range(90):
                w.run(60); c=x.captain; k=(c.left,c.over_head_order,c.commands,x.people.captain.where,str(x.people.captain.hull),h.visiting,bool(x.ship.extra.get("hove_to")))
                if k!=last: st(w,x,h,"boat"); last=k
        if s=="director":
            w,x,h=A._his_ship_and_he_away(); print("   it is under way, no order"); 
            real=A._run_until
            def ru(w,c,hrs): w.world_order('ship "X": order heave to for a glass'); return real(w,c,hrs)
            A._run_until=ru; w,x,h=A._his_ship_and_he_away("heave to"); A._run_until=real; t0=w.clock.tick; st(w,x,h,"away")
            for k in range(4): w.run(900); st(w,x,h,"")
        if s in("home","silent"):
            w,x,h=A._his_ship_and_he_away('standing order "my own": every hour, heave the log',"heave to"); t0=w.clock.tick; w.world_order('ship "X": under the orders of the ship')
            b0=x.standing.books_loaded(); o0=[r.name for r in getattr(x.standing,"orders",[])] if isinstance(getattr(x.standing,"orders",None),list) else None
            w.run(900); 
            if s=="silent": h._lose_deck("silent","no reply for an hour")
            w.submit("make the signal to make sail"); w.run(900); st(w,x,h,"signalled"); w.run(1800); print("   ",ups(x)); say=lambda: x.submit("read the standing orders").text[:900]
            print("    book before",b0,"after",x.standing.books_loaded(),"\n    ",say())
            w.world_order(f"person: {x.people.captain.name} comes aboard the X"); w.run(60); st(w,x,h,"home"); print("    told",[n for n in h.agent.notices]); w.run(600); print("    left over",[n for n in h.agent.notices],repr(x.captain.taken_up)); st(w,x,h,"ten minutes on")
    except Exception as e:
        import traceback; traceback.print_exc()
