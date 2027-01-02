# again675.py WIND MIN MARK: the named course steered, asked again when steady on it as the answer bids, and that steered: words, water, track
import sys,os,math; S='SCRATCH'; os.chdir(f'{S}/p1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import at_anchor_in,events,CARRICK_ROAD
from freesail.world.geo import bearing_and_distance as bd
from freesail.orders import navigation as N
wd,mn,mark=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
w=at_anchor_in(CARRICK_ROAD,heading=wd,wind=wd,start=datetime(1805,6,14,10,0)); w.submit('get under way')
while w.at_anchor: w.run(10)
w.run(int(mn*60)); at=w.clock.tick; r=w.submit(f'shape a course for {mark}'); c=r.data['water']['course_deg']; w.submit(f'steer {c:.0f}'); rd=False
print('####',wd,mn,mark,'first:',r.text[r.text.find('She has water on it'):][:230])
for s in range(10,2400,10):
    w.run(10)
    if not rd and abs((math.degrees(w.ship.dyn.heading)-c+180)%360-180)<5 and N.manoeuvre_in_hand(w.ship) is None and N.COURSE_PENDING not in w.ship.extra:
        rd=True; q=w.submit(f'shape a course for {mark}'); i=q.text.find('She has water on it'); print('  at',s,'asked again:',q.text[i:][:330] if i>=0 else q.text[-330:]); p=w.position; n=len(w.log); ac=w.navigation.account_now(); print('   account off %.1f cables'%(bd(ac,p)[1]/185.2), 'speed %.1f'%(w.ship.dyn.u*1.944))
        if q.data.get('water'): print('   >',w.submit(f"steer {q.data['water']['course_deg']:.0f}").text[:200])
    if rd:
        for e in list(w.log)[n:]:
            if e.kind in('lookout.land_ahead','ship.aground','ship.wore','ship.tacked'): b=bd(p,w.position); print('    ',e.tick-at,e.text[:130],'| made %.0f %.2f nm'%(b[0],b[1]/1852))
        n=len(w.log)
    if events(w,'ship.aground'): break
