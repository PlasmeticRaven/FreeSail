# ruff: noqa
"""Her captain, a scripted model, writes an order in her book, leaves her hove to; a signal takes her up; home. Is the book as it was, and is the word true? python book.py [silent]"""
import sys, re
import tests.test_captain_away as A
w,x,h=A._his_ship_and_he_away("heave to"); w.world_order('ship "X": under the orders of the ship')
def book(): return sorted(r.name for r in x.standing.book.rules)

from freesail.agents import tools as T
from freesail.world import movement
him=x.people.captain; movement.put_aboard(w,him,x); w.run(5)
for t in ('standing order "my own": every hour, heave the log','belay the standing order "bearings"'): print("  ",str(T.call(x,"captain","submit_order",{"text":t}))[:140])
w.run(60); movement.put_aboard(w,him,w.own); w.run(5); print("   hove to",bool(x.ship.extra.get("hove_to")),"left",x.captain.left)
b=book(); print("left  ",b); w.run(900)
if len(sys.argv)>1: h._lose_deck("silent","no reply for an hour")
w.submit("make the signal to make sail"); w.run(900); print("up    ",book()); w.run(3600)
print("kept for him:",x.captain.taken_up[:60]); w.world_order(f"person: {x.people.captain.name} comes aboard the X"); print("at once",[n[:60] for n in h.agent.notices]); w.run(120); print("home  ",book(),"same",book()==b); print("told",[n for n in h.agent.notices if 'took her' in n],"| deck",h.agent.deck,"rules' captain commands",x.captain.commands)
print("notices",h.agent.notices[-3:],"\nlog",[e.text[:140] for e in x.log if "takes her up" in e.text],"| turns the model had",getattr(h.model,"calls",None) and len(h.model.calls), "| in its prompt:",any("took her up" in str(m) for m in getattr(h.agent,"turns",[]) or []))
