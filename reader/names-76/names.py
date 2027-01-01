# ruff: noqa
"""df498cb68: my two musts again; the roads judged apart; the captain's call by its other words; what a yes to one name allows."""
import sys; from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
from tests.test_captains_no_153 import *  # noqa
from tests.test_captains_leave_153 import _seated,HIS
def give(w,t,**k): return str(tools.call(w,OFFICER,"submit_order",{"text":t,**k}))
def ask(w,q,a="no"): w.submit(f"ask the captain {q}",actor=HIS); return w.submit(f"tell the officer {a}").text
def no(r): return "REFUSED" if "said no to it" in r else "refused otherwise" if "may not" in r else "carried"
royals=lambda w: [k for k in (w.ship.parts if isinstance(w.ship.parts,dict) else {p.id:p for p in w.ship.parts}) if "royal" in str(k) and "yard" not in str(k)][:3]
print("== the musts"); 
for q,t in (("may I come to an anchor, sir?","let go the best bower"),("may I let go the anchor, sir?","come to an anchor"),("may I heave to, sir?","back the main topsail")):
    w,h=_seated(*WHOLE); ask(w,q); r=no(give(w,t)); ask(w,q,"yes"); print("  ",q,t,"|",r,"| after a yes:",h.agent.forbidden,no(give(w,t)))
print("== calling the captain")
for q in ("may I call the captain, sir?","may I send for the captain, sir?","may I pass the word for the captain, sir?","may I wake the captain, sir?"):
    w,h=_seated(*WHOLE); ask(w,q); w.submit("go below"); print("  ",q,h.agent.forbidden,"|",[no(give(w,t)) for t in ("call the captain","send for the captain","pass the word for the captain")])
for o in ("do not send for the captain","you may not send for me","do not call me"):
    w,h=_seated(*WHOLE); w.submit(o if o.startswith("you") else f"tell the officer {o}"); w.submit("go below"); print("  ",o,h.agent.forbidden,"|",no(give(w,"call the captain")))
print("== royals and all sail")
def area(w): 
    from freesail.api import readings as R
    e=w.submit("the sails set"); return e.text
for q,t in (("may I set the royals, sir?","make all sail"),("may I set the topgallants, sir?","set plain sail"),("may I set the studdingsails, sir?","make all sail"),("may I take in the royals, sir?","shorten sail")):
    w,h=_seated(*WHOLE); w.submit("cross the topgallant yards"); w.submit("cross the royal yards"); w.run(1500); w.submit("take in the royals") if "set the royals" in q else None; w.run(600); ask(w,q); r=give(w,t); w.run(1800); print("  ",q,"|",t,no(r),"|",[e.text[:90] for e in list(w.log) if "royal" in e.text.lower() and ("set" in e.text or "sheet" in e.text)][-2:]," || ",r[:300])
