"""312's trial: a captain bound into a port with the anchorage beyond the reach of its road. wait312.py SHIP PORT LAT LON HEAD START(ISO) WIND HOURS [seed]"""
import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import bearing_and_distance as bd
from datetime import datetime
ship,pid,lat,lon,head,start,wind,H=sys.argv[1:9]; seed=int(sys.argv[9]) if len(sys.argv)>9 else 7
w=make_world(seed,f"data/ships/{ship}.yaml",Scenario(start_time=datetime.fromisoformat(start),wind_from_deg=float(wind),wind_speed_kn=12.0,gustiness=0.0,variability=0.0,
  position={"lat_deg":float(lat),"lon_deg":float(lon)},region="channel-west",ports=["falmouth","plymouth","brest","weymouth","poole","st-malo"],nation="denmark",ship_heading_deg=float(head),ship_speed_kn=4.0,intent=f"bound for {w.name if False else {'st-malo':'St Malo','brest':'Brest'}[pid]}"))
port=w.ports.ports[pid]; ago=0; last=None
while w.clock.tick<float(H)*3600:
    w.run(60); c=w.captain
    if w.ship.extra.get("aground"): ago+=60
    st=(c.state,bool(c.intent.done))
    if st!=last:
        print(w.clock.tick,w.clock.ship_time,st,"off the anchorage %.2f nm, off the road %.2f"%(bd(w.position,port.anchorage.position)[1]/1852,bd(w.position,port.outer_road.position)[1]/1852),flush=True); last=st
    if c.intent.done and w.clock.tick-ago>0 and st[0]=="in port" and bd(w.position,port.anchorage.position)[1]<1852: break
print("aground min",ago//60,"end",w.clock.tick,w.clock.ship_time)
for e in w.log:
    if "does not serve" in e.text or e.kind in("ship.aground","ship.brought_up","captain.plan","ship.aweigh") or "tide to go in" in e.text: print("  ",e.tick,e.kind,e.text[:200])
