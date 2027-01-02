# v675.py WIND MIN MARK: one road out on 675, the named course steered, told line by line
import sys,os,math; S='SCRATCH'; os.chdir(f'{S}/p1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import at_anchor_in,events,CARRICK_ROAD
from freesail.world.geo import bearing_and_distance as bd
from freesail.orders import navigation as N
wd,mn,mark=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
w=at_anchor_in(CARRICK_ROAD,heading=wd,wind=wd,start=datetime(1805,6,14,10,0)); w.submit('get under way')
while w.at_anchor: w.run(10)
w.run(int(mn*60)); at=w.clock.tick; n=len(w.log); p=w.position; r=w.submit(f'shape a course for {mark}'); print(r.text[-420:]); c=r.data['water']['course_deg']; print('>',w.submit(f'steer {c:.0f}').text)
done=False
for s in range(0,1800,30):
    w.run(30)
    for e in list(w.log)[n:]:
        if e.kind in('lookout.land_ahead','lookout.closing','ship.aground','ship.wore','ship.tacked','evolution.started','helm.steady','work.belayed') and 'sheet' not in e.text: print('   ',e.tick-at,e.kind,e.text[:170])
    n=len(w.log); h=math.degrees(w.ship.dyn.heading)%360
    if not done and abs((h-c+180)%360-180)<4:
        done=True; W,here,_=N._water_by_the_chart(w.ship); b=bd(p,w.position); print('   == round at',s+30,'s, %.1f cables off where she was told, bearing %.0f; water on the course from here %.2f nm'%(b[1]/185.2,b[0],W(here,math.radians(c))/1852))
    if events(w,'ship.aground'): break
