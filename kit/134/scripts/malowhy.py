"""why 'the anchorage' does not give the order at St Malo: each half minute within 2 miles, what the book reads"""
import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import bearing_and_distance as bd
from datetime import datetime
w=make_world(7,"data/ships/merchant-brig.yaml",Scenario(start_time=datetime(1805,6,12,14,0),wind_from_deg=0.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,
  position={"lat_deg":48.80,"lon_deg":-2.20},region="channel-west",ports=["falmouth","plymouth","brest","weymouth","poole","st-malo"],nation="denmark",ship_heading_deg=160.0,ship_speed_kn=4.0,intent="bound for St Malo"))
port=w.ports.ports["st-malo"]; road=port.anchorage.position
said=False
while w.clock.tick<13800:
    w.run(60); casts=[(e.tick,e.kind,e.text[:60]) for e in w.log[-40:] if e.kind.startswith("sounding") and e.tick>w.clock.tick-60]
    d=bd(w.position,road)[1]
    if d<4500:
        eng=getattr(w,"standing_orders",None) or getattr(w,"standing",None)
        if not said:
            said=True
            c=w.captain
            print("fills",{k:v for k,v in c._fills().items() if "anchor" in k})
            print([l for l in c._book_lines(c.state) if "anchor" in l])
            print("standing attr",type(eng).__name__, [a for a in dir(eng) if not a.startswith("_")][:40])
            print("orders now", getattr(eng,"orders",None))
        v=w.readings
        def g(n):
            try: return v.value(n)
            except Exception as e: return "ERR "+type(e).__name__
        print(w.clock.tick,round(d),"depth",g("depth_fathoms"),g("depth"),"speed",g("speed"),"water",round((g("depth of water") or 0)/1.8288,1) if not isinstance(g("depth of water"),str) else g("depth of water"),"dist",g("distance to the road of St Malo"),"state",w.captain.state,"casts",casts)
