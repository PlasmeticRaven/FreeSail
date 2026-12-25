# ruff: noqa
"""Our officer, with leave, and our captain both aboard the X: the captain takes the leave back there, by name; both come home, and
the officer gives the order. python both_away.py <leave: named|told> "<his words>" """
import sys
import joined as J
from freesail.agents import tools
kind,words=sys.argv[1:3]
G=["you may tack ship","you may set the royals"] if kind=="named" else ["tell the officer to tack ship","tell the officer to set the royals"]
J.SC["b"]=["!seat us",*G,J.AWAY,J.CA]
w,ref=J.play("b"); us=w.first_hull; print("aboard the X:",J.st(w),ref)
if words!="nothing":
    e=w.submit(words); print("SAID",e.kind,"|",e.text[:200]); w.run(5)
h=next(a for hh in w.hulls.values() for a in hh.agents.values())
def bring(o):
    e=w.submit(o)
    if e.kind=="order.rejected": print("  ",o,"|",e.text[:200])
    for _ in range(120):
        w.run(60)
        if not us.dealings.boat.away and str(us.people.captain.hull)==str(us.id) and us.people.captain.aboard: break
bring("come aboard")
if J.O not in us.agents: bring("send the boat to the X for Mr Pearce")
for _ in range(60):
    if J.O in us.agents: break
    w.run(60)
print("home:",J.st(w))
if J.O in us.agents:
    a=us.agents[J.O]; 
    if a.agent.paused: w.submit("resume the officer of the watch")
    for o in ("tack ship","set the royals"): print("THE OFFICER ORDERS",o,"->",str(tools.call(us,J.O,"submit_order",{"text":o}))[:220])
