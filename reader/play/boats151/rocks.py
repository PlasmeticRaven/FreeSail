"""A launch sent from her ship to the quay, and to a ship, with a charted rock straight in the way: ports found by the chart. rocks.py K N"""
import sys,math; sys.path.insert(0,'.'); from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario; from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files; from freesail.world.geo import destination,bearing_and_distance,Position
N=int(sys.argv[2]); c=load_chart('atlantic-east'); done=0
def go(port,at,order,name,ahead=None):
    w=make_world(7,'data/ships/frigate-36.yaml',Scenario(start_time=datetime(1805,6,10,10,0),wind_from_deg=225.0,wind_speed_kn=5.0,gustiness=0.0,variability=0.0,position=dict(lat_deg=at.lat_deg,lon_deg=at.lon_deg),chart='atlantic-east',ports=[port])); w.run(30); w.submit('let go the best bower'); w.run(200); ship=w.own; e=w.submit('go to the launch'); 
    if e.kind=='order.rejected': print('   no boat',e.text[:120]); return
    for o in ('give way',order): e=w.submit(o)
    b=w.own; near=9e9
    for k in range(100):
        w.run(30); near=min(near,min((bearing_and_distance(b.position,f.position)[1] for f in name),default=9e9)); end=[x for x in b.log if x.kind in('boat.at_quay','boat.mark','ship.foundered','boat.lost')]
        if end or b.id not in w.hulls: break
    w.run(120); L=[(x.tick,x.kind,x.text[:200]) for x in b.log if x.kind.startswith(('boat.at','boat.mark','ship.ag','ship.le','ship.fo','ship.af','boat.lost','ground','damage','ship.st')) or 'ock' in x.text and 'ahead' in x.text]
    print(f'   {order}: in the world {b.id in w.hulls}, nearest the rock {near:.0f} m, {"AGROUND ON ROCK" if (b.ship.extra.get("aground") or {}).get("rock") else ""}'); [print('      ',x) for x in L[:3]+L[-3:]]
for port in sorted(port_files()):
    try: P=load_port(port_files()[port],c); q=P.shore.position if hasattr(P,'shore') else None
    except Exception as e: continue
    if q is None: continue
    for f in c.dangers_about(q,2500.0) if False else [x for x in c.nearby(q,2600.0,tuple(k for k in ('rock','ledge','danger','shoal','island','islet'))) if x.is_ground]:
        br,d=bearing_and_distance(q,f.position)
        if c.danger_under(f.position,br,9.0,0.9,0.5,dangers=[f]) is None: continue  # one a launch would strike
        if not 400<d<2200: continue
        b=math.degrees(br) if abs(br)<=6.3 else br; s=destination(f.position,b%360,500.0)
        if (c.depth_at(s) or 0)<8 or c.dangers_about(s,60.0): continue
        # water on the line but for the rock
        ok=True
        for m in range(60,int(d)+400,60):
            p=destination(s,(b+180)%360,float(m)); dd=c.depth_at(p) or 0
            if dd<1.5 and bearing_and_distance(p,f.position)[1]>250 and bearing_and_distance(p,q)[1]>350: ok=False;break
        if not ok: continue
        print(f'== {port}: {getattr(f,"modern",f.name if hasattr(f,"name") else "")} {d:.0f} m from the landing, dries {getattr(f,"dries_m",None)}',flush=True); go(port,s,'pull for the quay',[f]); done+=1; break
    if done>=N: break
print('ended 0')
