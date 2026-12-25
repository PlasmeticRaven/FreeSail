import sys,os,math; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world.geo import bearing_and_distance as BD
ship,hour,wind,hrs=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); at=(48.80,-2.20) if len(sys.argv)<6 else tuple(map(float,sys.argv[5].split(',')))
w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=wind,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":at[0],"lon_deg":at[1]},region="channel-west",ports=["falmouth","plymouth","brest","weymouth","poole","st-malo"],nation="denmark",ship_heading_deg=160.0,ship_speed_kn=4.0,intent="bound for "+(os.environ.get('TO') or 'St Malo')))
p=w.ports.ports[(os.environ.get('TO') or 'St Malo').lower().replace(' ','-')]; dr=w.ship.hull.spec.draught_m; T=f'{ship} h{hour} w{wind:.0f}'; n=0; least=(99,); road=None; agr=0; last=''
nm=lambda q: BD(w.position,q.position)[1]/1852
print('==',T,'draught',dr,'start tide',round(w.tide_height_m,1),flush=True)
for k in range(int(hrs*60)):
    w.run(60)
    d=w.chart.depth_at(w.position); u=99 if d is None else d+w.tide_height_m-dr
    if u<least[0]: least=(round(u,2),round(w.clock.tick/3600,1),round(w.position.lat_deg,4),round(w.position.lon_deg,4))
    if w.ground.aground: agr+=1
    L=list(w.log)
    for e in L[n:]:
        if e.kind in('ship.brought_up','ship.under_way','ship.aground','ship.afloat','port.pilot_aboard','port.pilot_off','captain.state','captain.plan','port.arrived','port.pilot_away') or (e.kind=='order.rejected' and 'station' in e.text):
            s=f'{e.kind} | {e.text[:150]}'
            if s!=last: print(T,'%.2f'%(e.tick/3600),s,'| tide %.1f, bay %.1f road %.1f nm'%(w.tide_height_m,nm(p.outer_road),nm(p.anchorage)),flush=True)
            last=s
    n=len(L)
    if w.at_anchor and nm(p.anchorage)<0.5 and road is None: road=w.clock.tick
    if road and w.clock.tick-road>14*3600: break
print('##',T,'END %.1f h'%(w.clock.tick/3600),'at anchor',w.at_anchor,'bay %.2f road %.2f nm'%(nm(p.outer_road),nm(p.anchorage)),'least under her',least,'minutes aground',agr,'state',getattr(w.captain,'state',None),flush=True)
