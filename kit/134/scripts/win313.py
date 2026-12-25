"""The whole log of a window in the St Malo case, with way, sail and phase. win313.py SHIP HOUR WIND FROM TO"""
import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import bearing_and_distance as bd
from datetime import datetime
ship,hour,wind,a,b=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
w=make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=wind,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,
  position={"lat_deg":48.80,"lon_deg":-2.20},region="channel-west",ports=["falmouth","plymouth","brest","weymouth","poole","st-malo"],nation="denmark",ship_heading_deg=160.0,ship_speed_kn=4.0,intent="bound for St Malo"))
road=w.ports.ports["st-malo"].anchorage.position
w.run(a-30); n=len(w.log)
while w.clock.tick<b:
    w.run(60)
    for e in w.log[n:]:
        if e.kind not in("lead.cast",): print("   ",e.tick,e.kind,e.text[:190])
    n=len(w.log)
    inst=[(i.evo.id,str(getattr(i,"phase",""))[:20],i.waiting) for i in w.ship.extra["evolutions"].instances]
    k=[(str(x)) for x in (getattr(next((i.script for i in w.ship.extra["evolutions"].instances if i.evo.id=="come_to_anchor" and getattr(i,"script",None)),None),"__dict__",{}) or {}).items()][:0]
    r=w.readings.value
    print(w.clock.tick,"hd %s spd %s ground %s off mark %.0f under %s"%(r("heading"),r("speed"),r("speed_over_ground") if "speed_over_ground" in getattr(w.readings,"NAMES",[]) else "",bd(w.position,road)[1],r("depth_of_water")),inst,flush=True)
