# nin37.py TREE : the ninth, its last course alone, and its neighbours in time
import sys,os,math,json; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import at_anchor_in,events
def go(orders,gaps,after=210,show=False):
    w=at_anchor_in({"lat_deg":50.1631,"lon_deg":-5.0345},heading=0.0,wind=0.0,start=datetime(1805,6,14,10,0)); w.submit('get under way')
    while w.at_anchor: w.run(1)
    w.run(after); T=w.clock.tick; n=len(w.log)
    for o,g in zip(orders,gaps): w.submit(o); w.run(g)
    last=w.clock.tick
    while w.clock.tick-T<2700 and not events(w,'ship.aground'): w.run(10)
    a=events(w,'ship.aground'); print(t,orders,gaps,after,'aground %.1f min'%((a[0].tick-T)/60) if a else 'afloat',round(math.degrees(w.ship.dyn.target_heading)%360),flush=True)
    if show: [print('     ',e.tick-T,e.kind,e.text[:190]) for e in list(w.log)[n:] if e.kind in('helm.set','helm.order','work.belayed','evolution.done_already','ship.wore','ship.tacked','helm.course_given','ship.aground','evolution.waiting') or 'wear' in e.text.lower()]
X=['steer W by N','steer S by E','steer NW']
go(X,[120,120,120],show=True); go(['steer NW'],[1]); 
go(X,[30]*3)
import sys as _s; _s.exit()
