# the fourteen new marks: the deepest water by the chart inside a mile and a half, and inside two and a quarter, of the road (his distance is by his own account, so he can be out)
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.geo import destination as D,bearing_and_distance as BD
c=load_chart('atlantic-east')
for k in sys.argv[1:]:
    p=load_port(port_files()[k],c); o=p.outer_road; m=(c.feature(o.feature_id) if o.feature_id else None) or c.find_feature(o.name)
    f=lambda R:max((c.depth_at(D(o.position,b,r*1852)) or 0)/1.8288 for b in range(0,360,10) for r in [x/8 for x in range(0,int(R*8)+1)])
    print(f'{k:12s} at the road {c.depth_at(o.position)/1.8288:4.0f} | within 1.5 miles {f(1.5):4.0f} | within 2.25 {f(2.25):4.0f} | the mark lies {BD(m.position,o.position)[1]:.0f} m from the port file\'s road')
