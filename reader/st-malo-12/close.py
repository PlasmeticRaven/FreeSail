import sys,os; sys.path.insert(0,os.getcwd()); a=sys.argv
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world.geo import bearing_and_distance as BD
ship,hour,wind,t0,t1=a[1],int(a[2]),float(a[3]),float(a[4]),float(a[5])
w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=wind,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":48.80,"lon_deg":-2.20},region="channel-west",ports=["falmouth","plymouth","brest","weymouth","poole","st-malo"],nation="denmark",ship_heading_deg=160.0,ship_speed_kn=4.0,intent="bound for St Malo"))
R=w.ports.ports['st-malo'].anchorage.position; w.run(int(t0*3600)); n=len(list(w.log))
while w.clock.tick<t1*3600:
    w.run(30); L=list(w.log); b,d=BD(R,w.position)
    print('%.2f'%(w.clock.tick/3600),'from road %4.0f m brg %03.0f'%(d,b),'hd %03.0f'%(__import__('math').degrees(w.ship.heading)%360),'sog %.1f'%(w.ship.speed_kn if hasattr(w.ship,'speed_kn') else -1),'depth %.1f'%(w.chart.depth_at(w.position) or -9),'tide %.1f'%w.tide_height_m,'ANCH' if w.at_anchor else '','AGR' if w.ground.aground else '',flush=True)
    for e in L[n:]:
        if any(s in e.kind for s in('order','pilot','ship.','captain','evolution.started','evolution.wait','lead','anchor','ground')) and 'leeway' not in e.kind: print('        ',e.tick,e.kind,'|',e.text[:210])
    n=len(L)
    if w.ground.aground: break
