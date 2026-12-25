"""St Malo: how far the captain thinks he is from the road's mark, beside the truth, as he comes to his anchor"""
import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import bearing_and_distance as bd
from datetime import datetime
ship,hour,wind=sys.argv[1],int(sys.argv[2]),float(sys.argv[3])
w=make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=wind,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,
  position={"lat_deg":48.80,"lon_deg":-2.20},region="channel-west",ports=["falmouth","plymouth","brest","weymouth","poole","st-malo"],nation="denmark",ship_heading_deg=160.0,ship_speed_kn=4.0,intent="bound for St Malo"))
road=w.ports.ports["st-malo"].anchorage.position; n=0
while w.clock.tick<15600:
    w.run(60); d=bd(w.position,road)[1]
    if d<2600 or n:
        a=w.navigation.account_now(); da=bd(a,road)[1]
        ev=[(e.tick,e.kind,e.text[:110]) for e in w.log[n:] if e.kind in("order.accepted","port.pilot_berth","ship.anchored","ship.brought_up","evolution.failed","ship.aground","evolution.belayed") and ("nchor" in e.text or "berth" in e.text or "round" in e.text)]
        dn=w.navigation.doubt_now(); print(w.clock.tick,"true",round(d),"account",round(da),"apart",round(bd(a,w.position)[1]),"doubt",round(max(dn["sigma_east_nm"],dn["sigma_north_nm"])*1852),"leg",w.captain.leg_i,"of",len(w.captain.legs),(w.captain.legs[w.captain.leg_i].words,round(bd(a,w.captain.legs[w.captain.leg_i].position)[1]),w.captain.legs[w.captain.leg_i].reached_nm,round(bd(w.captain.legs[w.captain.leg_i].position,road)[1])) if w.captain.leg_i<len(w.captain.legs) else None,"pilot",bool(w.captain._pilot_has_conn()),*ev)
        if any(e[1] in("ship.brought_up","ship.aground") for e in ev): break
    n=len(w.log)
