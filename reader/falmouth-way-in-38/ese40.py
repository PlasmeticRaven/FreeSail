import sys,os; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,_pilot_aboard,events
w=world_at({"lat_deg":50.1211,"lon_deg":-5.0333},heading=0.0,speed=4.0,ship='data/ships/frigate-36.yaml',wind=112.0,start=datetime(1805,6,14,14,0),ports=['falmouth']); _pilot_aboard(w); w.submit('set plain sail'); w.submit('let the pilot take her in')
for k in range(120):
    w.run(60)
    if events(w,'ship.aground'): break
for e in w.log:
    if 'pilot' in str(e.actor).lower() or e.kind.startswith(('port.','ship.aground','ship.wore','ship.tack','ship.miss','evolution.failed')): print(e.tick,e.kind,e.text[:190])
