# ruff: noqa
"""M3 again: let go five miles off, the captor stands on out to sea. python stood_out.py <wind|begun> <hour> <hours> [course]
Each hour: where the prize is, asleep or not; then the player comes back and asks for her."""
import sys
from company import start, prize
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
W={"begun":None,"north":(0.0,14.0),"onshore":(170.0,24.0),"west":(270.0,26.0),"east":(90.0,14.0),"ssw":(200.0,13.0)}
n,hour,hours=sys.argv[1],int(sys.argv[2]),float(sys.argv[3])
w=start(50.06,-4.97,wind=W[n],when=f"1805-06-12T{hour:02d}:00"); h=prize(w); v=h.vessel; N=units.NAUTICAL_MILE
road=w.dealings.ports["falmouth"].outer_road.position; tr=[]; slept=None; inn=None; far=0
if len(sys.argv)>4: print(w.submit(sys.argv[4]).text)
while w.clock.tick<hours*3600:
    w.run(300); d=bd(v.position,road)[1]/N; t=w.clock.tick
    if not h.awake and slept is None: slept=(t,round(d,2),[(k[0],str(k[-1])[:30]) for k in v.plan])
    if slept: far=max(far,d)
    if inn is None and (v.state=="in port" or h.at_anchor): inn=(t,round(d,2),v.state)
    if t%1800<300: tr.append(round(d,1))
print(n,hour,"slept",slept,"| in",inn,"| farthest after sleep %.1f"%far,"| done",v.done,"state",v.state,"awake",h.awake,"| court",(v.prize or {}).get("court_due"),"| struck",[e.tick for e in h.log if e.kind=="ship.aground"],"| each half hour",tr)
print("   told",[(e.tick,e.text) for e in w.log if e.kind.startswith(("squadron","prize.")) and e.tick>121])
for q in ("prize","squadron"): print("  ",q,"->",str((w.readings.value(q) or {}).get("words"))[:400])
