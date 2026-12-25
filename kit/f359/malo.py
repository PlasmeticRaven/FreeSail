"""A captain bound for St Malo, off Cape Frehel: python3 malo.py ROOT TAG SHIP HOUR WIND [HOURS]"""
import sys,os; root,tag,ship,hour,wind=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),float(sys.argv[5]); H=float(sys.argv[6]) if len(sys.argv)>6 else 16
sys.path.insert(0,root); os.chdir(root)
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import Position,bearing_and_distance as bd
w=make_world(7,f"{root}/data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=wind,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":48.80,"lon_deg":-2.20},region="channel-west",ports=["falmouth","plymouth","brest","weymouth","poole","st-malo"],nation="denmark",ship_heading_deg=160.0,ship_speed_kn=4.0,intent="bound for St Malo"))
A=Position(48.64532,-2.04358); order=None; anch=None; ag=None; seen=0
for k in range(int(H*60)):
    w.run(60)
    for e in list(w.log)[seen:]:
        if "'the anchorage'" in e.text and e.kind=="order.accepted" and order is None: order=(e.tick,round(bd(w.position,A)[1]))
        if e.kind=="ship.anchored": anch=(e.tick,round(bd(w.position,A)[1]),e.text[:48])
        if e.kind=="ship.aground" and ag is None: ag=(e.tick,round(bd(w.position,A)[1]),e.text[:60])
    seen=len(w.log)
print(tag,ship,"%02d:00"%hour,int(wind),"| ordered",order,"| anchored",anch,"| aground",ag,"| ends %d m from the anchorage"%bd(w.position,A)[1],"|",w.log.digest()[:16],flush=True)
