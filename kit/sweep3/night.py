# night.py PORT SHIP HOUR DIST BEARING(of the start from the outer road, or -) : bound in by night with a fair wind; where she takes the ground, and what is there
import sys,os; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import chart as CH; from freesail.world.ports import load_port,port_files
from freesail.world.geo import Position as Q,bearing_and_distance as BD,destination as D
k,ship,hour,dist,b=sys.argv[1:6]; c=CH.load_chart('atlantic-east'); p=load_port(port_files()[k],c); O=p.outer_road.position
at=D(O,float(b),float(dist)*1852); hd=BD(at,O)[0]
w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,int(hour),0),wind_from_deg=(hd+180)%360,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg},chart='atlantic-east',ports=[k],nation='denmark',ship_heading_deg=hd,ship_speed_kn=4.0))
w.captain.set_intent('bound for '+w.dealings.ports[k].name.split(',')[0]); tr=[]
for m in range(12*60):
    w.run(60); q=w.position; d=c.depth_at(q); tr.append((m+1,round(q.lat_deg,4),round(q.lon_deg,4),None if d is None else round(d,1)))
    if w.ground.aground or (w.at_anchor and m>200): break
print('##',k,ship,'from',b,dist,'nm |','AGROUND' if w.ground.aground else 'not','at minute',m+1,'at %.5f %.5f'%(q.lat_deg,q.lon_deg),'%.2f nm from the road'%(BD(q,O)[1]/1852),'chart depth',d)
print('   track',tr[-12:]); f=sorted((BD(q,x.position)[1],x.id,x.kind,x.reach_m if hasattr(x,'reach_m') else None) for x in c.features.values())[:5]; print('   near',[(round(a),i,kk,r) for a,i,kk,r in f])
for L in list(w.log)[-6:]: print('   ',L.tick//60,L.kind,L.text[:200])
