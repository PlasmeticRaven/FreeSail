# every marked outer road with more than 80 fathoms by the chart anywhere inside a mile and a half of it, and those that have it only inside two and a quarter
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.geo import destination as D
c=load_chart('atlantic-east'); n=0
for k,f in port_files().items():
    p=load_port(f,c); o=p.outer_road
    if not o or not ((c.feature(o.feature_id) if o.feature_id else None) or c.find_feature(o.name)): continue
    n+=1; g=lambda R:max((c.depth_at(D(o.position,b,r/8*1852)) or 0)/1.8288 for b in range(0,360,10) for r in range(0,int(R*8)+1))
    a,b=g(1.5),g(2.25)
    if b>80: print(f'{"WITHIN 1.5" if a>80 else "only 2.25 "} {k:27s} road {c.depth_at(o.position)/1.8288:4.0f} | 1.5: {a:4.0f} | 2.25: {b:4.0f} | {p.name} | {o.name}')
print(n,'marked')
