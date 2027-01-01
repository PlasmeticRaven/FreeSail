import sys,os; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
for wd in (135,180,225,270,90):
    for h in (6,12):
        sc=Scenario(start_time=datetime(1805,6,14,h,0),wind_from_deg=float(wd),wind_speed_kn=12.0,gustiness=0.0,variability=0.0,ship_heading_deg=330.0,ship_speed_kn=4.0,position={'lat_deg':39.855,'lon_deg':4.335},chart='atlantic-east',ports=['port-mahon'])
        w=make_world(7,'data/ships/frigate-36.yaml',sc); w.submit('set plain sail'); w.captain.set_intent('bound for Port Mahon'); end='at sea'
        for k in range(150):
            w.run(60); a=[e for e in w.log if e.kind in('ship.aground','ship.anchored')]
            if a: end=a[0].kind[5:]+' '+a[0].text[:90]; break
        print(t,wd,h,end,w.clock.tick,round(w.position.lat_deg,4),round(w.position.lon_deg,4),flush=True)
