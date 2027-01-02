import sys,os,math; S='SCRATCH'; os.chdir(f'{S}/p1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import at_anchor_in,events,CARRICK_ROAD
from freesail.world.geo import bearing_and_distance as bd
from freesail.orders import navigation as N
dt=int(sys.argv[1]) if len(sys.argv)>1 else 0
w=at_anchor_in(CARRICK_ROAD,heading=337.5,wind=337.5,start=datetime(1805,6,14,10,0)); w.submit('get under way')
while w.at_anchor: w.run(10)
w.run(330); w.submit('shape a course for Ushant'); w.submit('steer 138'); w.run(400+dt)
fs=w.chart.features; fs=fs.values() if isinstance(fs,dict) else fs
rk=[f for f in fs if 'Black Rock' in str(f.name) and bd(w.position,f.position)[1]<4000][0]
ac=w.navigation.account_now(); W,acc,reach=N._water_by_the_chart(w.ship); q=w.submit('shape a course for Ushant')
print(q.text[q.text.find('She has water on'):][:260]); print(w.navigation.tide_allowed()); wt=q.data.get('water')
b,d=bd(w.position,rk.position); b2,d2=bd(acc,rk.position); print('rock from her %.0f %.2f cables; from the account %.0f %.2f cables'%(b,d/185.2,b2,d2/185.2),'extent',getattr(rk,'radius_m',None))
if not wt: sys.exit()
c=wt['course_deg']
for dd in (-10,0,10): print(c+dd,'water acct %.0f true %.0f'%(W(acc,math.radians(c+dd)),W(w.position,math.radians(c+dd))))
h0=math.degrees(w.ship.dyn.heading)%360; w.submit(f'steer {c:.0f}'); p=w.position
for s in range(0,400,20):
    w.run(20); x=bd(p,w.position); y=bd(w.position,rk.position); print(s+20,'head %.0f kn %.1f made %.0f %.2f cables; rock %.0f %.2f cables off'%(math.degrees(w.ship.dyn.heading)%360,w.ship.dyn.u*1.944,x[0],x[1]/185.2,y[0],y[1]/185.2))
    if events(w,'ship.aground'): print('ASHORE'); break
