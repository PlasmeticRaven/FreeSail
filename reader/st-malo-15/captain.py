# a captain bound for St Malo from off Cape Frehel, by his own rules: reads and prints only. Run from the root of a tree.
# captain.py SHIP HOUR(.5 allowed) WIND KNOTS SEED HOURS
import sys,os; sys.path.insert(0,os.getcwd())
from datetime import datetime,timedelta
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world.geo import Position as Q,bearing_and_distance as BD
ship=sys.argv[1]; hour,wind,kn=map(float,sys.argv[2:5]); seed=int(sys.argv[5]); hrs=float(sys.argv[6])
w=make_world(seed,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12)+timedelta(hours=hour),wind_from_deg=wind,wind_speed_kn=kn,gustiness=0.0,variability=0.0,position={"lat_deg":48.80,"lon_deg":-2.20},region="channel-west",ports=["falmouth","plymouth","brest","weymouth","poole","st-malo"],nation="denmark",ship_heading_deg=160.0,ship_speed_kn=4.0,intent="bound for St Malo"))
A=Q(48.64532,-2.04358); T=f'{os.path.basename(os.getcwd())} {ship} h{hour:g} w{wind:.0f} {kn:.0f}kn s{seed}'; dr=w.ship.hull.spec.draught_m; n=0; agr=0; first=None; let=None; up=0; road=None; last=''
m=lambda: BD(A,w.position)[1]
while w.clock.tick<hrs*3600:
    w.run(60)
    if w.ground.aground:
        agr+=1
        if first is None: first=(round(w.clock.tick/3600,2),round(m()),round(BD(A,w.position)[0]))
    L=list(w.log)
    for e in L[n:]:
        t=e.text
        if e.kind in('ship.brought_up','ship.aground','port.pilot_aboard','port.pilot_off','captain.state','ship.dragging') or ('refus' in t.lower() and 'berth' in t.lower()) or ('let go' in t.lower() and 'order' in e.kind) or ('come to an anchor' in t.lower() and 'order' in e.kind):
            s=f'{e.kind} | {t[:230]}'
            if s!=last: print(T,'%.2f'%(e.tick/3600),s,'| tide %.1f, %.0f m from the anchorage'%(w.tide_height_m,m()),flush=True)
            last=s
    n=len(L)
    if m()<1500: up=1
    if up and w.at_anchor and road is None: road=w.clock.tick; let=round(m())
    if road and w.clock.tick-road>13*3600: break
print('##',T,'END %.1f h'%(w.clock.tick/3600),'went up' if up else 'stayed in the bay','| let go',let,'m off | aground first (h, m off, bearing)',first,'| minutes aground',agr,'| at anchor',w.at_anchor,'%.0f m off'%m(),'|',getattr(w.captain,'state',None),flush=True)
