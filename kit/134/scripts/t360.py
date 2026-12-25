import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.world import captains as C
from freesail.world.geo import bearing_and_distance as bd, destination
from freesail.api.session import make_world
from freesail.core.world import Scenario
from datetime import datetime
from pathlib import Path
ports=sorted(p.stem for p in Path("data/ports").glob("*.yaml"))
w=make_world(7,"data/ships/merchant-brig.yaml",Scenario(start_time=datetime(1805,6,12,9,0),wind_from_deg=270.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":48.32,"lon_deg":-4.72},chart="atlantic-east",ports=ports,nation="france",ship_heading_deg=100.0,ship_speed_kn=4.0,intent="bound for Brest"))
c=w.captain; n=[]
for pid,p in sorted(w.ports.ports.items()):
    c.intent.destination=pid
    f=c._fills().get("lead_from")
    if f!="6": n.append((pid,f))
print(n)
c.intent.destination="brest"
road=w.ports.ports["brest"].outer_road.position; an=w.ports.ports["brest"].anchorage.position
casts=[]; seen=0
while w.clock.tick<9000:
    w.run(60); 
    for e in w.log[seen:]:
        if e.kind in("sounding","order.accepted","port.pilot_aboard") and ("lead" in e.text or e.kind!="order.accepted"): print(e.tick,e.kind,e.actor,e.text[:90],round(bd(w.position,an)[1]/1852,1),"leg",c.leg_i,c.legs[c.leg_i].kind if c.leg_i<len(c.legs) else None, c.state)
    seen=len(w.log)
    if bd(w.position,an)[1]<5*1852: break
