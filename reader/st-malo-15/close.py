# the last of a captain's way up, every half minute, with what was said: close.py SHIP HOUR WIND KNOTS SEED FROM TO (hours)
import sys,os,math; sys.path.insert(0,os.getcwd()); a=sys.argv
from datetime import datetime,timedelta
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world.geo import Position as Q,bearing_and_distance as BD
hour,wind,kn=map(float,a[2:5]); seed=int(a[5]); t0,t1=map(float,a[6:8])
w=make_world(seed,f'data/ships/{a[1]}.yaml',Scenario(start_time=datetime(1805,6,12)+timedelta(hours=hour),wind_from_deg=wind,wind_speed_kn=kn,gustiness=0.0,variability=0.0,position={"lat_deg":48.80,"lon_deg":-2.20},region="channel-west",ports=["falmouth","plymouth","brest","weymouth","poole","st-malo"],nation="denmark",ship_heading_deg=160.0,ship_speed_kn=4.0,intent="bound for St Malo"))
A=Q(48.64532,-2.04358); w.run(int(t0*3600)); n=len(list(w.log)); dr=w.ship.hull.spec.draught_m
while w.clock.tick<t1*3600:
    w.run(30); b,d=BD(A,w.position); z=w.chart.depth_at(w.position)
    print('%.2f'%(w.clock.tick/3600),'%4.0f m %03.0f'%(d,b),'hd %03.0f'%(math.degrees(w.ship.heading)%360),'water %.1f'%(z+w.tide_height_m),'at datum %.1f'%z,'tide %.1f'%w.tide_height_m,'ANCH' if w.at_anchor else '','AGROUND' if w.ground.aground else '',w.position.lat_deg.__round__(5),w.position.lon_deg.__round__(5),flush=True)
    L=list(w.log)
    for e in L[n:]:
        if e.tick<13300 or 'nchor' in e.text or 'erth' in e.text: print('       ',e.tick,e.kind,e.actor,'|',e.text[:300])
    n=len(L)
    if w.ground.aground: break
