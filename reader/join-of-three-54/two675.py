import sys,os,math; S='SCRATCH'; os.chdir(f'{S}/p1'); sys.path.insert(0,os.getcwd())
from tests.test_ports import FRIGATE,events,world_at
from freesail.world.geo import bearing_and_distance as bd,destination
from freesail.orders import navigation as N
la,lo,wind,hd,place=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
v=world_at({'lat_deg':la,'lon_deg':lo},ship=FRIGATE,heading=hd,speed=5.0,wind=wind); v.submit('set plain sail'); v.submit('trim sails'); v.run(700)
acc=v.navigation.account_now(); print('acct off',bd(v.position,acc),'here',v.position,'depth',v.chart.depth_at(v.position),'need',v.ship.hull.spec.draught_m,'head',math.degrees(v.ship.dyn.heading)%360)
r=v.submit(f'shape a course for {place}'); print(r.text); c=r.data['water']['course_deg']; print(r.data['water'],v.navigation.tide_allowed())
W,here,reach=N._water_by_the_chart(v.ship); print('water there',W(here,math.radians(c)),'from true',W(v.position,math.radians(c)))
for q,nm in((v.position,'true'),(acc,'acct')): print(nm,[round(v.chart.depth_at(destination(q,c,m)) or -1,1) for m in range(0,3000,150)])
print(v.submit(f'steer {c:.0f}').text); p=v.position;n=len(v.log)
for s in range(0,1500,120):
    v.run(120)
    for e in list(v.log)[n:]:
        if e.kind in('lookout.land_ahead','lookout.closing','ship.aground'): print('    ',e.tick,e.kind,e.text[:200])
    n=len(v.log); b=bd(p,v.position); print(v.clock.tick,'made %.0f %.2f nm'%(b[0],b[1]/1852),'head %.0f kn %.1f'%(math.degrees(v.ship.dyn.heading)%360,v.ship.dyn.u*1.944),'depth',v.chart.depth_at(v.position))
    if events(v,'ship.aground'): break
