import sys,os; S='SCRATCH'; os.chdir(f'{S}/b1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at
for ship in ('brig','cutter','xebec','lugger','corvette-20'):
  for hh in (6,10,13,20):
    w=world_at({"lat_deg":49.6,"lon_deg":-5.4},heading=0.0,speed=0.0,ship=f'data/ships/{ship}.yaml',wind=0.0,wind_kn=0.0,start=datetime(1805,6,14,hh,0),**({'fit':'gun lugger 1795'} if ship=='lugger' else {}))
    w.submit('sweep her'); w.run(900); s=w.ship.extra['sweeps']; print(ship,hh,s.manned,'of',s.number,[e.text[:140] for e in w.log if e.kind.startswith(('crew','evolution','ship.sweeps'))][:4],flush=True)
