# why.py WIND MIN MARK [leg]: at the last asking, the water on the course named: from her account, from her true place, at her own speed, and from where the turn leaves her
import sys,os,math; S='SCRATCH'; os.chdir(f'{S}/p1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import at_anchor_in,events,CARRICK_ROAD
from freesail.world.geo import bearing_and_distance as bd
from freesail.orders import navigation as N
wd,mn,mark=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
w=at_anchor_in(CARRICK_ROAD,heading=wd,wind=wd,start=datetime(1805,6,14,10,0)); w.submit('get under way')
while w.at_anchor: w.run(10)
w.run(int(mn*60)); K=N.WATER_AT_KN
def W(p,c,kn=None):
    N.WATER_AT_KN=kn or K; x=N._water_by_the_chart(w.ship)[0](p,math.radians(c)); N.WATER_AT_KN=K; return 'clear' if x==math.inf else '%.2f'%(x/1852)
ask=True
for s in range(300):
    if ask:
        q=w.submit(f'shape a course for {mark}'); wt=(q.data or {}).get('water')
        if not wt: break
        c=wt['course_deg']; u=w.ship.dyn.u*1.944; ac=w.navigation.account_now(); h=math.degrees(w.ship.dyn.heading)%360; w.submit(f'steer {c:.0f}'); ask=False; again='if she comes round' in q.text
        if not again: L=(w.clock.tick,c,u,bd(ac,w.position)[1]/185.2,W(ac,c),W(w.position,c),W(w.position,c,(max(u,.5),)),h); 
        p0=w.position
    w.run(10)
    if not again and abs((math.degrees(w.ship.dyn.heading)-c+180)%360-180)<3: break
    if events(w,'ship.aground'): break
    if again and abs((math.degrees(w.ship.dyn.heading)-c+180)%360-180)<5 and N.manoeuvre_in_hand(w.ship) is None and N.COURSE_PENDING not in w.ship.extra: ask=True
print(wd,mn,mark,'course %.0f from head %.0f, %.1f kn, account out %.1f cables; water by the account %s, from her true place %s, there at her own speed %s'%(L[1],L[7],L[2],L[3],L[4],L[5],L[6]),'; steady on it %.1f cables on: %s'%(bd(p0,w.position)[1]/185.2,W(w.position,L[1])),'at her speed',W(w.position,L[1],(max(w.ship.dyn.u*1.944,.5),)))
