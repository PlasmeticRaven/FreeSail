import sys,os,math; S='SCRATCH'; t,port,ship,kn,hr,wd=sys.argv[1:7]; order=sys.argv[7] if len(sys.argv)>7 else 'get under way'; act=sys.argv[8] if len(sys.argv)>8 else None; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
at=load_port(port_files()[port],load_chart('atlantic-east')).anchorage.position; h=float(hr)
w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,int(h),int(h%1*60)),wind_from_deg=float(wd),wind_speed_kn=float(kn),gustiness=0.0,variability=0.0,position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg},chart='atlantic-east',ports=[port]))
w.run(60); w.submit('let go the best bower'); w.run(300); n=len(w.log); w.submit(order,**({'actor':act} if act else {}))
for k in range(48*5):
    w.run(20); d=w.ship.dyn
    if '-q' not in sys.argv and k%3==2 and w.clock.tick>900: print('   ',w.clock.tick,'head',round(math.degrees(d.heading)%360),'wind off',round((float(wd)-math.degrees(d.heading)+180)%360-180),'u %.2f v %.2f'%(d.u*1.944,d.v*1.944),'yards',[round(math.degrees(y.brace_angle)) for y in w.ship.spars.values() if y.is_yard and 'topsail' in y.id][:3],'depth',round((w.chart.depth_at(w.position) or 0),1))
    for e in list(w.log)[n:]:
        if e.kind in('evolution.step','evolution.failed','ship.aground','ship.under_way','ship.aback') or 'lies to the tide' in e.text: print(e.tick,e.kind,e.text[:200])
    n=len(w.log)
    if any(e.kind=='ship.aground' for e in w.log): break
print(t,port,ship,kn,hr,wd,order,'END','aground' if any(e.kind=='ship.aground' for e in w.log) else 'afloat')
