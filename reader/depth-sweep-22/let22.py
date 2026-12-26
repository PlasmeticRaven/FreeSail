# at each port's mark: (1) does she float on her whole circle at the lowest of the tide, by the rule and by my own count of the chart; (2) let go there in a wind from each of eight points, forty minutes: aground?
# let20.py OUT PORT... (run from the root of a tree)
import sys,os,json,math; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import regimes as R
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files; from freesail.world.tide import load_tide
from freesail.world.geo import destination as D,bearing_and_distance as BD
c=load_chart('atlantic-east'); t=load_tide(); out=open(sys.argv[1],'w')
for k in sys.argv[2:]:
    p=load_port(port_files()[k],c); m=p.anchorage.position
    for s in ('merchant-brig','frigate-36','seventy-four'):
        f=R.figures_of_file(f'data/ships/{s}.yaml'); lo=R.tide_span(t,m)[0]
        rule=R.floats_on_her_circle(c,t,m,f)
        # my own: the least water within each radius, less her draught at the lowest tide
        own=0
        for r in range(0,400,5):
            if min((c.depth_at(D(m,b,r)) or -9) for b in range(0,360,5))+lo-f.draught_m<0: break
            own=r
        g=[]
        for w in range(0,360,45):
            W=make_world(7,f'data/ships/{s}.yaml',Scenario(start_time=datetime(1805,6,12,8,0),wind_from_deg=float(w),wind_speed_kn=12.0,gustiness=0.,variability=0.,position={"lat_deg":m.lat_deg,"lon_deg":m.lon_deg},chart='atlantic-east',ports=[k],nation='denmark',ship_heading_deg=float(w)))
            W.submit('let go the best bower'); a=None
            for i in range(40):
                W.run(60)
                if W.ground.aground: a=i+1; break
            g.append((w,a,W.at_anchor,round(BD(m,W.position)[1])))
        print(json.dumps(dict(port=k,ship=s,rule=rule,clear_m=own,draught=round(f.draught_m,1),low=round(lo,2),aground=[x[0] for x in g if x[1]],when=[x[1] for x in g if x[1]],held=sum(x[2] for x in g),lay=[x[3] for x in g])),file=out,flush=True)
