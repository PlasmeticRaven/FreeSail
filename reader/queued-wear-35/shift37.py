import sys,os,math; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from tests.test_ports import events,FRIGATE
from freesail.core.world import Scenario
from freesail.api.session import make_world
from datetime import datetime
from tests.test_ports import START
def go(seed,var,wind,head,seq,gap=30):
    sc=Scenario(start_time=START,wind_from_deg=wind,wind_speed_kn=12.0,gustiness=var,variability=var,ship_heading_deg=head,ship_speed_kn=4.0,position={"lat_deg":49.6,"lon_deg":-5.4},chart='channel-west')
    w=make_world(seed,FRIGATE,sc); w.submit('set plain sail'); w.run(900); n=len(w.log)
    for o in seq: w.submit(o); w.run(gap)
    w.run(2400); d=w.ship.dyn; L=[e.text[-60:] for e in list(w.log)[n:] if 'other tack now' in e.text]
    return d.helm_mode.value,round(math.degrees(d.target_heading)%360),L
print(t,'pinned: wind W, SSE... then E', go(7,0.0,270.0,180.0,['steer NE','steer E']), go(7,0.0,270.0,0.0,['steer SE','steer E']))
print(t,'pinned: wind N', go(7,0.0,0.0,270.0,['steer SE','steer S']), go(7,0.0,0.0,270.0,['wear ship','steer S']))
k=0
for s in range(1,11):
    r=go(s,0.3,0.0,270.0,['steer SE','steer S'],60); k+=not(r[0]=='heading' and r[1]==180); print(t,'shifting',s,r,flush=True)
print(t,'lost',k,'of 10')
