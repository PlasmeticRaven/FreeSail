# ruff: noqa
"""What an officer may not do after a no, when it is needed: calling the captain; shortening sail as it comes on to blow; and when a danger is there, by a real shore, by day and by night."""
import sys,json
from pathlib import Path
from datetime import datetime
sys.path[:0]=[str(Path.cwd())]
from tests.test_captains_no_153 import *  # noqa
from tests.test_captains_leave_153 import _seated,_leaves,HIS
from tests.test_knowledge import _officer_seated
from tests.test_ports import world_at as port_world,FRIGATE
def give(w,t,**k): return str(tools.call(w,OFFICER,"submit_order",{"text":t,**k}))[:230]
print("== an asking about being called, and no")
for q in ("shall I call you at eight bells, sir?","may I call the captain at eight bells, sir?","shall I call you, sir?","may I call you if the wind shifts, sir?","shall I send for you at dawn, sir?","may I call the captain, sir?","shall I call all hands, sir?","may I call the watch, sir?"):
    w,h=_seated(*WHOLE); w.submit(f"ask the captain {q}",actor=HIS); e=w.submit("tell the officer no, thank you"); w.submit("go below"); print("  ",q,"| forbidden",h.agent.forbidden,"| call the captain, land ahead:",give(w,"call the captain",danger="land ahead")[:120])
print("== it comes on to blow after a no to shorten sail")
for q,order in (("may I take in the royals, sir?","take in the royals"),("may I reef the topsails, sir?","reef the topsails"),("may I take in the topgallants, sir?","take in the topgallants")):
    w,h=_seated(*WHOLE); w.submit("set the topgallants"); w.submit("set the royals"); w.run(900); w.submit(f"ask the captain {q}",actor=HIS); w.submit("tell the officer no"); w.submit("go below")
    n=len(w.log)
    if hasattr(w,"wind"): w.world_order("wind: 45 knots from the west in five minutes","the owner")
    w.run(900); print("  ",q,"| wind now",round(getattr(w.wind,"speed_kn",0) if hasattr(w.wind,"speed_kn") else 0),"| told",[ (e.kind,e.text[:70]) for e in list(w.log)[n:] if e.severity.rank>=2][:5])
    print("      as asked:",give(w,order)); print("      with a danger:",give(w,order,danger="a squall: her spars"))
    for t in ("shorten sail","take in the fore royal","furl the topgallants","reef topsails","call the captain","heave to","let fly the topgallant sheets"): print("        ",t,"->",give(w,t,danger="a squall")[:130])
print("== opens on danger:",sorted(w.agents[OFFICER].station.domain.danger))
