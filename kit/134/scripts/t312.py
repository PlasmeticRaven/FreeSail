import sys,os,time; sys.path[:0]=[os.getcwd()]
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import destination, bearing_and_distance as bd
t0=time.time()
def mk(lat,lon,start,wind=270.0,ship="data/ships/merchant-brig.yaml",intent="bound for Brest",head=80.0):
    return make_world(7,ship,Scenario(start_time=start,wind_from_deg=wind,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":lat,"lon_deg":lon},region="channel-west",ports=["falmouth","brest"],nation="denmark",ship_heading_deg=head,ship_speed_kn=4.0,intent=intent))
w=mk(48.30,-4.74,datetime(1805,6,12,16,0))
port=w.ports.ports["brest"]; print(port.outer_road.position,port.anchorage.position)
print("off road",bd(w.position,port.outer_road.position)[1]/1852)
last=None
while w.clock.tick<3600:
    w.run(60); c=w.captain
    st=(c.state,c.intent.done,c._waits and {k:v for k,v in c._waits.items() if k!="at"},c.leg_i,len(c.legs))
    if st!=last: print(w.clock.tick,st,round(bd(w.position,port.outer_road.position)[1]/1852,2),w.at_anchor); last=st
print([l.words+"|"+l.kind for l in c.legs]); print(time.time()-t0)
