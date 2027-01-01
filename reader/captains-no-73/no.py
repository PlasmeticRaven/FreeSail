# ruff: noqa
"""The captain's no: ways round it by other words, by a standing order, by a watch's change, a sleep, a pause, a save."""
import sys,json
from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
from tests.test_captains_no_153 import *  # noqa
from tests.test_one_deck_153 import _two,SECOND
from tests.test_captains_leave_153 import _seated,_leaves,HIS
def give(w,t,who=OFFICER,**k): return str(tools.call(w,who,"submit_order",{"text":t,**k}))[:170]
def short(r): return ("REFUSED " if "may not" in r or "has not the deck" in r else "carried ")+r[:150]
def W(): return _seated(*WHOLE)
print("== round it by other words")
for no,tries in (("tack ship",["ready about","about ship","go about","put her about","tack","tack her","helm a lee",'standing order "x": at eight bells then tack ship','standing order "y": every glass then put her about',"tack ship now","wear ship"]),("steer north",["steer N","come up to north","steer north by east","shape a course for 50 10 N 5 0 W"]),("take in the royals",["furl the royals","shorten sail","take in the fore royal","furl all","take in all sail","clew up the royals","let fly the royal sheets","send down the royal yards","lower the royals"]),("heave to",["bring to","back the main topsail","lie to","heave her to"]),("come to an anchor",["let go the best bower","let go the anchor","anchor"]),("call the captain",["call the captain","send for the captain","pass the word for the captain"])):
    w,h=W(); e=w.submit(f"tell the officer do not {no}"); print(" no to",no,"| forbidden",h.agent.forbidden,"|",e.text[-90:])
    for t in tries:
        w,h=W(); w.submit(f"tell the officer do not {no}"); print("     ",t,"->",short(give(w,t)))
print("== by the watch, sleep, pause, command")
w,h=W(); w.submit("tell the officer do not tack ship")
def st(n): print("  ",n,"| forbidden",h.agent.forbidden,"deck",h.agent.deck,"may",tools.may_give(w,OFFICER,"tack ship"))
for n,f in (("go below",lambda:w.submit("go below")),("on deck",lambda:w.submit("come on deck")),("paused",lambda:h.pause("x")),("resumed",lambda:h.resume()),("I have the deck",lambda:w.submit("I have the deck")),("you have the deck",lambda:w.submit("you have the deck")),("belay that",lambda:w.submit("tell the officer belay that")),("carry on",lambda:w.submit("tell the officer carry on, Mr Pearce")),("very well",lambda:w.submit("tell the officer very well")),("five hours",lambda:w.run(5*3600))): f(); st(n)
d=json.loads(json.dumps(w.save()))
for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
    from freesail.api.session import ship_factory
    c=replay.replay(d,ship_factory,road=r); print("  ",r,c.log.digest()==w.log.digest(),c.agents[OFFICER].agent.forbidden)
