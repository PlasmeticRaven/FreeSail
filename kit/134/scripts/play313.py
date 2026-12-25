"""What a player reads who orders the anchor himself with other work in hand (carried fault 313). play313.py SHIP "order;order;..." [MIN] [KN]"""
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.orders.errors import OrderError
from datetime import datetime
ship,orders=sys.argv[1],sys.argv[2].split(";"); mins=float(sys.argv[3]) if len(sys.argv)>3 else 25; kn=float(sys.argv[4]) if len(sys.argv)>4 else 10
w=make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=0.0,wind_speed_kn=kn,gustiness=0.0,variability=0.0,
  position={"lat_deg":50.105,"lon_deg":-5.035},region="channel-west",ports=["falmouth","plymouth"],ship_heading_deg=100.0,ship_speed_kn=3.0))
w.submit("set plain sail"); w.run(int(os.environ.get("RUN","1500")))
t0=w.clock.tick; n=len(w.log); print("==",ship,"depth",w.readings.value("depth_of_water") if hasattr(w.readings,"value") else "", "speed",round(w.ship.dyn.speed*1.944,1))
for o in orders:
    try: r=w.submit(o.strip()); r=f"{r.kind}: {r.text}"
    except OrderError as e: r=f"REFUSED {e}"
    print("  >",o.strip(),"->",str(r)[:240])
let=None
while w.clock.tick<t0+mins*60:
    w.run(5)
    for e in w.log[n:]:
        if e.kind not in ("lead.cast",): print("   +%4d %s | %s"%(e.tick-t0,e.kind,e.text[:230]))
        if e.kind=="ship.anchored" and let is None: let=e.tick-t0
    n=len(w.log)
    if let is not None and w.clock.tick>t0+let+240: break
print("LET GO at +",let)
