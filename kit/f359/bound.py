# a captain into a port from the offing, out of it from the anchorage, or blockading it. Reads and prints only.
# sail.py in|out|blockade PORT DEST SHIP WIND HOUR HOURS [LAT,LON]
import sys,os,math; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import captains as C, chart as CH; from freesail.world.ports import load_port,port_files
from freesail.world.geo import Position as Q,bearing_and_distance as BD,destination as D
a=sys.argv; way,k,dest,ship=a[1:5]; wind=float(a[5]); hour=int(a[6]); hrs=float(a[7])
c0=CH.load_chart('atlantic-east'); p=load_port(port_files()[k],c0); A=p.anchorage.position; O=p.outer_road.position
at=Q(*map(float,a[8].split(','))) if len(a)>8 else (A if way=='out' else D(O,BD(A,O)[0],3.5*1852)); hd=wind if way=='out' else BD(at,O)[0]
w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=wind,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg},chart='atlantic-east',ports=[k,dest],nation='denmark' if way!='blockade' else 'britain',ship_heading_deg=hd,**({} if way=='out' else {'ship_speed_kn':4.0})))
if way=='out': w.run(10); w.submit('let go the best bower'); w.run(300)
nm=w.dealings.ports[dest if way=='out' else k].name; it={'in':'bound for '+nm,'out':'bound for '+nm,'blockade':'blockade '+nm}[way]
T=f'{os.path.basename(os.getcwd())} {way} {k} {ship} w{wind:.0f} h{hour}'
try: w.captain.set_intent(it)
except Exception as e: print('##',T,'REFUSED',type(e).__name__,e); sys.exit()
TR=[]; n=len(list(w.log)); last=''; out='time'; lead=0; least=(99,)
for s in range(int(hrs*60)):
    w.run(60); q=w.position; d=w.chart.depth_at(q)
    u=(d if d is not None else 99)+w.tide_height_m-w.ship.hull.spec.draught_m
    if u<least[0]: least=(round(u,1),w.clock.tick//60)
    TR.append((w.clock.tick//60,round(q.lat_deg,5),round(q.lon_deg,5),round(d or 0,1),round(w.tide_height_m,1)))
    L=list(w.log)
    for e in L[n:]:
        t=e.text
        if 'pilot water' in str(e.actor) or "'pilot water'" in t: lead+=1
        if e.kind in('captain.state','ship.anchored','ship.brought_up','ship.aground','port.pilot_aboard','captain.plan','ship.dragging') or 'anchor' in t.lower() and e.kind in('evolution.failed','order.rejected','order.accepted') or 'Belay the anchor' in t or 'too deep' in t or 'no bottom' in t:
            x=f'{e.kind} | {t[:230]}'
            if x!=last: print('   ',e.tick//60,x,'| %.1f fm here, %.2f nm from the road, %.2f from the anchorage'%((d or 0)/1.8288,BD(q,O)[1]/1852,BD(q,A)[1]/1852),flush=True)
            last=x
    n=len(L)
    if w.ground.aground: out='AGROUND'; break
    if way=='in' and w.at_anchor and BD(q,A)[1]<1100: out='at anchor in the port'; break
    if way=='out' and BD(q,A)[1]>9*1852: out='gone to sea'; break
print('##',T,'|',out,'at minute',w.clock.tick//60,'| anchored',w.at_anchor,'| %.2f nm from the road %.2f from the anchorage'%(BD(q,O)[1]/1852,BD(q,A)[1]/1852),'in %.0f fm'%((d or 0)/1.8288),'| least under her',least,"| lines of 'pilot water'",lead,'|',getattr(w.captain,'state',None),flush=True)

print('last places',TR[-14:])
q=w.position
near=sorted((round(BD(q,f.position)[1]),round(BD(q,f.position)[0]),f.id,f.kind,getattr(f,'extent_m',None)) for f in w.chart.features.values() if BD(q,f.position)[1]<1500)[:8]; print('near',near)
G=[(e.tick//60,e.kind,e.text[:300]) for e in w.log if 'ground' in e.kind or 'aground' in e.text.lower() or 'strikes' in e.text.lower()]; print(G[:4]); print('level',w.chart.level_at(q),'draught',w.ship.hull.spec.draught_m)
