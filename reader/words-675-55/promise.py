# promise.py WIND: from Carrick Road, every answer 675 gives (the first, and the one when steady if the words bid it), steered: the water promised, and how far she made before she struck, if she did
import sys,os,math; S='SCRATCH'; os.chdir(f'{S}/p1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import at_anchor_in,events,CARRICK_ROAD
from freesail.world.geo import bearing_and_distance as bd
from freesail.orders import navigation as N
wd=float(sys.argv[1]); cut=lambda t:(lambda i:t[i:].split(' Helm ord')[0].split(" '")[0] if i>=0 else '')(t.find('She has water on it'))
for mn in (3,4,4.5,5.5,6.5,8):
  for mark in ('Ushant','Plymouth'):
    w=at_anchor_in(CARRICK_ROAD,heading=wd,wind=wd,start=datetime(1805,6,14,10,0)); w.submit('get under way')
    while w.at_anchor: w.run(10)
    w.run(int(mn*60)); legs=[]; ask=True
    for s in range(0,3000,10):
        if ask:
            q=w.submit(f'shape a course for {mark}'); wt=(q.data or {}).get('water'); ask=False
            if not wt: legs.append([w.clock.tick,'NONE '+('given' if 'she is given' in q.text else ''),None,0,w.position]); again=False
            else:
                h=math.degrees(w.ship.dyn.heading)%360; c=wt['course_deg']; w.submit(f'steer {c:.0f}'); again='if she comes round' in q.text and len(legs)<4
                legs.append([w.clock.tick,cut(q.text)[26:],c,abs((c-h+180)%360-180),w.position])
        w.run(10)
        if events(w,'ship.aground'): break
        if again and abs((math.degrees(w.ship.dyn.heading)-c+180)%360-180)<5 and N.manoeuvre_in_hand(w.ship) is None and N.COURSE_PENDING not in w.ship.extra: ask=True
    g=events(w,'ship.aground'); L=legs[-1]
    print(wd,mn,mark,'legs',len(legs),'| last:',L[1][-150:],'| turn %.0f'%L[3],'| made %.2f nm'%(bd(L[4],w.position)[1]/1852),f'ASHORE after {g[0].tick-L[0]} s '+('ROCK' if 'rock)' in g[0].text else '') if g else 'afloat',flush=True)
