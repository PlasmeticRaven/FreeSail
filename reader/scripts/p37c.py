"""A sail's state asked from below by an officer without the deck: `submit_order` and `readings`,
and whether the answer follows what is done on deck meanwhile."""
import sys
from tests.test_crews import hove_to_world
from tests.test_director import seat_officer
from freesail.agents.fake import Reply
from freesail.agents import tools as T
from freesail.agents.agent import SamplingPolicy
O="officer of the watch"
def said(w,st,name,**a): return str(T.call(w,st,name,a)).replace("\n"," ")[:230]
w=hove_to_world(); h=seat_officer(w,[Reply()]); w.run(1)
print("to gunroom:",said(w,O,"submit_order",text="go to the gunroom")); w.run(200)
print(said(w,O,"submit_order",text="where am i"))
A=["the fore topsail","what is the fore topsail","the topsails","the courses","the main topmast","the wind","the sails","the fore topsail yard","the wheel"]
def ask(when):
    print("--",when)
    for t in A: print("  ",t,"->",said(w,O,"submit_order",text=t))
ask("below, no deck")
for n in ("sails","sail","strain","fore_topsail","the fore topsail","wind_true"):
    for k in ("name","names","of"):
        if k in T.TOOLS["readings"].params: print("   readings",k,n,"->",said(w,O,"readings",**{k:n}))
print("   readings params:",T.TOOLS["readings"].params)
r=T.call(w,O,"readings",{}); print("   readings(): keys",list(r)[:40] if isinstance(r,dict) else str(r)[:300]); print("   'topsail' in readings():","topsail" in str(r))
w.submit("take in the fore topsail"); w.run(900); ask("after the captain has had it taken in, he still below")
w.needs.take_in_hand(w.stations.holder(O)).asleep="below"; ask("asleep")
