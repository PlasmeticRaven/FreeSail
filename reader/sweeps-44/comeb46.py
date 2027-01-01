# come46.py TREE : a player's ship under her sweeps told to come to an anchor
import sys,os,math; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,events
for ship in ('brig','xebec','cutter'):
  for kn,wd in ((0.,0.),(2.5,0.),(2.5,90.),(2.5,180.)):
    for sail in (True,False):
      for sw in (True,False):
        w=world_at({"lat_deg":50.1150,"lon_deg":-5.0200},heading=0.0,speed=1.0,ship=f'data/ships/{ship}.yaml',wind=wd,wind_kn=kn,start=datetime(1805,6,14,13,0),ports=['falmouth'])
        if sail: w.submit('set plain sail'); w.run(300)
        if sw: w.submit('sweep her')
        w.submit('steer north'); w.run(600); n=len(w.log); t0=w.clock.tick; p0=w.position; r=w.submit('come to an anchor'); first=None
        for k in range(120):
            w.run(30)
            if w.at_anchor: first=(k+1)/2; break
            if events(w,'ship.aground'): break
        g=events(w,'ship.aground'); print(t,ship,kn,wd,'sail' if sail else 'bare','SWEEPS' if sw else 'none','| anchored after min',first,'| ran on N',round((w.position.lat_deg-p0.lat_deg)*60,2),'nm |',(f'AGROUND {(g[0].tick-t0)//60}min' if g else ''),[(e.tick-t0,e.text[:110]) for e in list(w.log)[n:] if e.kind in('order.rejected','evolution.step','evolution.failed','evolution.started','evolution.waiting')][:5] if sw and not first else '',flush=True)
