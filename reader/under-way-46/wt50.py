# wt44.py TREE PORTS SHIPS KNOTS HOURS: weighed in every port's road, eight winds, no tack named / the tack she lies to
import sys,os,json,math; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
ch=load_chart('atlantic-east'); KN=.514444; R={}
for port in sys.argv[2].split(','):
  at=load_port(port_files()[port],ch).anchorage.position
  for ship in sys.argv[3].split(','):
    for kn in map(float,sys.argv[4].split(',')):
      for hr in map(int,sys.argv[5].split(',')):
        for wd in range(0,360,45):
          w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,hr,0),wind_from_deg=float(wd),wind_speed_kn=kn,gustiness=0.0,variability=0.0,position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg},chart='atlantic-east',ports=[port]))
          w.run(60); w.submit('let go the best bower'); w.run(300); n=len(w.log); w.submit('get under way'); aw=fill=cast=und=None; ast=0; x=None; end=''; two=None
          for k in range(4800):
              w.tick(); d=w.ship.dyn
              if k%5==0 or aw: 
                  for e in list(w.log)[n:]:
                      s=e.text
                      if 'is aweigh' in s and aw is None: aw=e.tick; x=(w.ship_x,w.ship_y); rel=(wd-math.degrees(d.heading)+180)%360-180; cur=w.ship.dyn.u
                      if 'right the helm' in s and cast is None: cast=e.tick; crel=(wd-math.degrees(d.heading)+180)%360-180
                      if ('She has way on her' in s or s.startswith('Brace up the after yards, set')) and aw: fill=fill or e.tick
                      if e.kind=='ship.under_way': und=und or (e.tick,s[:40])
                      if e.kind=='ship.aground': end='AGROUND'
                  n=len(w.log)
              if aw: ast=min(ast,d.u/KN); two=two or (w.clock.tick if d.u/KN>=2 else None)
              if end or (aw and w.clock.tick>aw+1500): break
          g=lambda a: None if a is None or aw is None else a-aw
          aback=sum(e.kind=='ship.aback' for e in w.log); made=round(math.hypot(w.ship_x-x[0],w.ship_y-x[1])) if x else None
          lies=[e.text[:120] for e in w.log if 'lies to the tide' in e.text]
          r=dict(end=end or ('ok' if und else 'not under way'),aweigh=aw,wind_off_bow_at_aweigh=x and round(rel),cast=g(cast),cast_wind=cast and round(crel),two_kn=g(two),fill=g(fill),under=und and (und[0]-(aw or 0),und[1]),astern=round(ast,1),aback=aback,made=made,u=round(w.ship.dyn.u/KN,1),lies=lies)
          R[f'{port}|{ship}|{kn}|{hr}|{wd}']=r; print(t,port,ship,kn,hr,wd,json.dumps(r),flush=True)
json.dump(R,open(f"{S}/out50/wt-{t}-{sys.argv[2].replace(',','_')}-{sys.argv[3].replace(',','_')}.json",'w'))
