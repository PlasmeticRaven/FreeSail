# tow51.py TREE: a ship afloat towed by her boat in a calm, four bearings: her motion to the last bit
import sys,os,math,hashlib; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
for ship in ('frigate-36','cutter'):
  for brg in ('','to the E','to the SW','to the NNW'):
    w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,9,0),wind_from_deg=90.,wind_speed_kn=1.5,gustiness=0.,variability=0.,ship_heading_deg=270.,ship_speed_kn=0.,position={"lat_deg":49.9,"lon_deg":-5.0},chart='channel-west'))
    w.run(5); r=w.submit(('tow her with the boat '+brg).strip()); h=hashlib.sha256()
    for k in range(1800):
        w.tick(); d=w.ship.dyn; h.update(repr((d.x,d.y,d.u,d.v,d.r,d.heading)).encode())
    print(ship,brg or 'ahead',r.kind,h.hexdigest()[:16],round(w.ship.dyn.u*1.944,2),round(math.degrees(w.ship.dyn.heading)%360,1),'stern' in (w.ship.extra.get('tow') or {}))
