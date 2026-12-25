# ruff: noqa
"""A prize let go off her port in a fair wind, the player standing off: her far plan, and does she ever get in?
python far_plan.py <hours> [hold]: 'hold' heaves the Amazon to where she is, else she goes on as begun"""
import sys
from company import start, prize
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
hours=float(sys.argv[1]); w=start(50.06,-4.97,when="1805-06-12T04:00"); h=prize(w); road=w.dealings.ports["falmouth"].outer_road.position; N=units.NAUTICAL_MILE; v=h.vessel; last=None; track=[]
if "hold" in sys.argv: w.submit("heave to")
if "south" in sys.argv: w.submit("steer south")
def plan(): return [(k[0],str(k[1])[:46]) if isinstance(k,(tuple,list)) and len(k)>1 else str(k)[:60] for k in (v.plan or [])][:6]
while w.clock.tick<hours*3600:
    w.run(300)
    if h.shape!=last: print(w.clock.tick,"shape",h.shape,"road %.1f nm"%(bd(h.position,road)[1]/N),"far state",v.state,"brain",getattr(v.brain,"state",None),"goal",getattr(v,"goal",None),"plan",plan(),flush=True); last=h.shape
    if w.clock.tick%3600<300: track.append(round(bd(h.position,road)[1]/N,1))
    if h.at_anchor or v.state in("in port","at anchor"): break
print("END",w.clock.tick,h.shape,v.state,"anchor",h.at_anchor,"hourly nm off the road",track,"plan",plan(),"| told",[(e.tick,e.text) for e in w.log if e.kind.startswith(("squadron","prize."))])
