"""The chart reader's case (VERDICT-12): a ship off St Malo, her captain bound in. malo313.py SHIP HOUR WIND [SEED] [HOURS]"""
import sys,os,json; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import bearing_and_distance as bd
from datetime import datetime
ship,hour,wind=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); seed=int(sys.argv[4]) if len(sys.argv)>4 else 7; H=float(sys.argv[5]) if len(sys.argv)>5 else 9
w=make_world(seed,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=wind,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,
  position={"lat_deg":48.80,"lon_deg":-2.20},region="channel-west",ports=["falmouth","plymouth","brest","weymouth","poole","st-malo"],nation="denmark",ship_heading_deg=160.0,ship_speed_kn=4.0,intent="bound for St Malo"))
port=w.ports.ports["st-malo"]; road=port.anchorage.position; ago=0; first=None; past=0; anch=None; near=9e9; ordered=None; pos0=None
seen=len(w.log)
while w.clock.tick<H*3600:
    w.run(30)
    d=bd(w.position,road)[1]; near=min(near,d)
    if w.ship.extra.get("aground"):
        ago+=30
        if first is None: first=(w.clock.tick,round(d),str(w.position))
    if any(e.kind=="ship.brought_up" for e in w.log[seen:]):
        anch=anch or (w.clock.tick,round(d),round(bd(w.position,port.outer_road.position)[1]))
        if w.clock.tick>anch[0]+7200: break
K=("ship.aground","ship.brought_up","ship.anchored","evolution.belayed")
def keep(e): t=e.text; return e.kind in K or "bring ship to anchor" in t or "follow 'heave" in t or "'Come to an anchor'" in t or "is the berth" in t or "let be" in t or (e.kind.startswith("order") and "anchor" in t)
print(f"== {ship} {hour:02d}:00 wind {wind:g} seed {seed}: aground {ago//60} min, first {first}; anchored (tick, m off the road's mark, m off the outer road) {anch}; nearest the mark {near:.0f} m; state {w.captain.state}; tick {w.clock.tick}")
for e in w.log:
    if keep(e): print("  ",e.tick,e.kind,e.text[:210])
