import sys,os,math; S='SCRATCH'; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,events
from freesail.world.geo import bearing_and_distance
n=0
for ship in sys.argv[1].split(','):
  for sail in (True,False):
    for kn,wd in ((0.0,0.),(0.9,150.),(2.0,150.),(2.9,150.),(2.0,330.)):
      for head in (0.,240.,330.):
        for seq in (['sweep her','steer 150'],['steer 150','sweep her'],['steer 150',60,'sweep her'],['sweep her',240,'steer 150']):
            w=world_at({"lat_deg":50.03,"lon_deg":-5.05},heading=head,speed=0.0,ship=f'data/ships/{ship}.yaml',wind=wd,wind_kn=kn,start=datetime(1805,6,14,2,0))
            if sail: w.submit('set plain sail'); w.run(60)
            p0=w.position
            for o in seq: w.run(o) if isinstance(o,int) else w.submit(o)
            w.run(3600); g=events(w,'ship.aground'); brg,d=bearing_and_distance(p0,w.position); hd=math.degrees(w.ship.dyn.heading)%360; n+=1
            bad=abs((hd-150+180)%360-180)>6
            if g or bad: print('BAD' if bad else 'AGROUND',ship,sail,kn,wd,head,seq,'head',round(hd),'made',round(d/1852,2),'to',round(brg),g[0].text[:80] if g else '',flush=True)
            if kn==0 and head==330 and ship=='brig': print('   made',round(d/1852,2),'to',round(brg),'head',round(hd),seq,flush=True)
print('runs',n)
