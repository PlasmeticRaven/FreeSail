# fore53.py TREE: a xebec full and by with her foresail in, or under her mizen alone, or her mainsail; twenty minutes of each
import sys,os; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from freesail.api.session import make_world; from freesail.core.world import Scenario
import math
for ship in ('xebec','merchant-xebec'):
  for kn in (12.,20.,28.,35.):
    for what in (['take in the foresail'],['take in the mainsail','take in the foresail'],['take in the mainsail'],['shift the foresail for the small foresail'],['shift the lateens for the small lateens']):
      w=make_world(7,f'data/ships/{ship}.yaml',Scenario(wind_from_deg=0.0,wind_speed_kn=kn,gustiness=0.3,ship_heading_deg=90.0,ship_speed_kn=4.0))
      w.submit('set plain sail'); w.run(900); w.submit('steer full and by'); w.run(300)
      for o in what: w.submit(o); w.run(120)
      a=b=0; lo=99; tot=0; T=4200 if 'lateens' in what[0] else 1500
      for _ in range(T): w.run(1); u=w.ship.dyn.u*1.944; a+=u<-.05; lo=min(lo,u); tot+=u; b+=not any(s.is_set for s in w.ship.sails.values())
      h=math.degrees(w.ship.dyn.heading)%360; print(t,ship,kn,what[-1] if len(what)==1 else 'under her mizen alone','| astern',a,'bare',b,'least %.1f mean %.1f'%(lo,tot/T),'off %d'%min(h,360-h),flush=True)
