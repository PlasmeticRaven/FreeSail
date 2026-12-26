# minute by minute, a captain into a port. lip.py PORT DEST SHIP WIND HOUR MINUTES LAT,LON FROM
import sys,os,math; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import chart as CH; from freesail.world.ports import load_port,port_files
from freesail.world.geo import Position as Q,bearing_and_distance as BD
a=sys.argv; k,dest,ship=a[1:4]; wind=float(a[4]); hour=int(a[5]); mins=int(a[6]); at=Q(*map(float,a[7].split(','))); fr=int(a[8])
c0=CH.load_chart('atlantic-east'); p=load_port(port_files()[k],c0); A=p.anchorage.position; O=p.outer_road.position
w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=wind,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg},chart='atlantic-east',ports=[k,dest],nation='denmark',ship_heading_deg=BD(at,O)[0],ship_speed_kn=4.0))
w.captain.set_intent('bound for '+w.dealings.ports[k].name); n=len(list(w.log))
for s in range(mins):
    old=w.position; w.run(60); m=w.clock.tick//60; q=w.position; L=list(w.log)
    if m>=fr:
        d=w.chart.depth_at(q); r=w.captain; 
        print(f"{m} {q.lat_deg:.5f},{q.lon_deg:.5f} d {(d or 0)/1.8288:.1f}fm road {BD(q,O)[1]/1852:.3f} anc {BD(q,A)[1]/1852:.3f} hdg {math.degrees(w.ship.heading)%360:.0f} moved {BD(old,q)[1]/30.87:.1f}kn st {r.state} | plan", [str(x)[:70] for x in (getattr(getattr(r,'planner',r),'plan',None) or [])[:3]])
        for e in L[n:]: print('      ',e.tick//60,e.tick%60,e.kind,'|',str(e.actor)[:16],'|',e.text[:260])
    n=len(L)
    if w.ground.aground: break
