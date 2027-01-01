# ruff: noqa
"""The captain called up, by the officer's own tool, by who has the deck; and woken otherwise."""
import sys,json
from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
from tests.test_captains_leave_153 import _seated,_tired,HIS,OFFICER,tools,needs_of,world_at
from freesail.core import replay
from freesail.agents import kept
from freesail.api.session import ship_factory
def last(w,n): return [e.text[:170] for e in list(w.log)[n:] if "wake" in e.text.lower() or "deck" in e.text]
def scene(name,before,then,call=True):
    w,h=_seated(); cap=_tired(w); heard=[]; w.needs.listeners.append(lambda e:heard.append(e.text))
    for o in before: w.submit(o) if isinstance(o,str) else o(w,h)
    w.submit("turn in"); w.run(5)
    for o in then: o(w,h) if callable(o) else w.submit(o)
    k=len(heard)
    if call: r=tools.call(w,OFFICER,"submit_order",{"text":"call the captain"}) if not h.agent.released else w.submit("call the captain",actor="the master").text
    w.run(5); print("==",name,"| asleep",bool(needs_of(cap).asleep),"at",cap.where,"| officer has deck",h.agent.has_deck,"| told:",heard[k:],flush=True)
scene("he had the deck and turned in",["I have the deck"],[])
scene("the officer had it before",["you have the deck"],[])
scene("he took it back in his cabin",["you have the deck"],["I have the deck"])
scene("the officer has stood down",["you have the deck"],[lambda w,h:h.stand_down("gone",by=OFFICER)])
scene("the officer paused",["you have the deck"],[lambda w,h:h.pause("owner") if hasattr(h,"pause") else None])
scene("his door gone, the deck his",["you have the deck"],[lambda w,h:(kept.keep(h,True),w.run(5))])
scene("turned in from the sick berth",["go to the sick berth","you have the deck"],[])
scene("a word said to him by another",["you have the deck"],[lambda w,h:w.submit("say to the captain Sir",actor="the master")],call=False)
scene("the officer takes the deck by being given it, called by the master",["I have the deck","go to the gunroom"],[])
def other(w,h):
    him=next(p for p in w.people.people if p.role=="master"); w.needs.take_in_hand(him); needs_of(him).awake_h=18.0; w.needs.sleep_below(him); print("   the master called:",w.needs.wake(him,None,"called",called=True))
scene("the master called up",["you have the deck"],[other],call=False)
scene("rises by his own order",["you have the deck"],["come on deck"],call=False)
