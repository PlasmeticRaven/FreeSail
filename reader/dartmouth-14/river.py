# the river about the anchorage, the way in, ships at their swing; reads and prints only
import sys,os,math; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import regimes as R; from freesail.world.geo import Position as P,destination as D,bearing_and_distance as BD
for reg in ('channel-west','channel-mid'):
    at=(50.20,-3.40)
    try: w=make_world(7,'data/ships/cutter.yaml',Scenario(start_time=datetime(1805,6,12,5,0),wind_from_deg=315.,wind_speed_kn=12.,position={"lat_deg":at[0],"lon_deg":at[1]},region=reg,ports=["dartmouth"],nation="britain"))
    except Exception as e: print(reg,'EXC',e); continue
    p=w.ports.ports['dartmouth']; c=w.chart; a=p.anchorage.position; m=p.mooring.position; o=p.outer_road.position
    print('=====',reg,'regions',getattr(c,'regions',None) and [getattr(x,'id',x) for x in c.regions][:4]); sp=R.tide_span(w.tide,a)
    for n,q in(('road',a),('mooring',m),('range',o)): print(n,round(q.lat_deg,4),round(q.lon_deg,4),'depth %.2f'%c.depth_at(q),'tide span',[round(x,2) for x in sp])
    for h in ('merchant-brig','frigate-36','sixty-four','seventy-four','three-decker'):
        f=R.figures_of_file(f'data/ships/{h}.yaml'); print('  ',h,'draught',round(f.draught_m,2),'swing',getattr(f,'swing_m',None),[(k,[round(x,2) if isinstance(x,float) else x for x in R.on_her_circle(c,w.tide,q,f)][:2]) for k,q in(('road',a),('mooring',m),('range',o))])
    print('depth at the datum about the anchorage: 40 m east-west, 60 m north-south; the anchorage at 0,0; + is north, right is east')
    for y in range(480,-541,-60): print('%5d '%y,' '.join('%5.1f'%(c.depth_at(D(D(a,90,x) if x>=0 else D(a,270,-x),0 if y>=0 else 180,abs(y))) or 0) for x in range(-280,321,40)))
    for t in ('to_sea','from_sea','inward','in_'): pass
    print([k for k in vars(p) if 'track' in k or k in('to_sea','from_sea')])
