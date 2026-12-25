# ruff: noqa
"""Who has the prize's conn when the rule would let her go: a scripted model at her captain's station.
python conn.py <model|player> <hours>"""
import sys
from company import start, prize
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import captain
from freesail.agents.model import Reply
who,hours=sys.argv[1],float(sys.argv[2])
w=start(50.06,-4.965); h=prize(w); told=[]; print("start",h.captain.state,h.captain._business)
script=[["keep your station"]] if who=="model_station" else [[]] if who=="model_quiet" else [["steer south"]]
def act(last,turns):
    told.extend(str(e.get("text")) for e in (last.get("log") or []) if "compan" in str(e.get("text")))
    if "tool_results" in last: return Reply()
    if not script or not script[0]: return Reply(calls=(call("stand_by",until="a glass"),))
    return Reply(calls=tuple(call("submit_order",text=x) for x in script.pop(0)))
if who.startswith("model"):
    m=Harness(h,captain(SamplingPolicy.in_lockstep(300,"notable","urgent"),3600,world=h),Fake([act],loop=True),save=lambda *_:None)
    m.model_name,m.door="the fake","runner"; m.start()
def line(): 
    c=h.captain; print(w.clock.tick,"state",c.state,"seated",c.seated,"commands",c.commands,"| station order",h.ship.extra.get("station") is not None,"| books",h.standing.books_loaded(),"| heading %.0f kn %.1f"%(__import__("math").degrees(h.ship.heading)%360,h.ship.speed_kn if hasattr(h.ship,"speed_kn") else -1),"| in set",[s.name for s in w.squadrons.sets if h.id in s.members],"| legs",[l.words for l in c.legs],"| aground",bool(h.ship.extra.get("aground")),"anchor",h.at_anchor,flush=True)
line(); n=0
while w.clock.tick<hours*3600: w.run(300); line()
print("PLAYER",[(e.tick,e.text) for e in w.log if e.kind.startswith(("squadron","prize")) and e.tick>125])
print("HER LOG",[(e.tick,e.kind,e.text[:130]) for e in h.log if e.tick>121 and e.kind.startswith(("captain","squadron","order.","agent.","ship.aground"))][-24:])
print("MODEL SAW OF IT",[x[:160] for x in told if "parts company" in x or "book" in x][:4])
