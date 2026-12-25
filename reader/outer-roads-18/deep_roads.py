# every port's outer road: is it marked, and too deep for a ship's cable (240 fathoms in the frigate and the schooner; three times the depth at the least)?
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.tide import load_tide; from freesail.world import regimes as R
from freesail.world.geo import destination as D
c=load_chart('atlantic-east'); t=load_tide(); n=0
for k,f in port_files().items():
    p=load_port(f,c); o=p.outer_road; d=c.depth_at(o.position); hi=R.tide_span(t,o.position)[1]; m=(c.feature(o.feature_id) if o.feature_id else None) or c.find_feature(o.name); n+=m is not None
    near=max((c.depth_at(D(o.position,b,1.5*1852)) or 0) for b in range(0,360,15))
    if (d+hi)/1.8288>40 or near/1.8288>80: print(f'{k:22s} road {(d+hi)/1.8288:5.0f} fathoms | deepest a mile and a half off, where he counts it reached: {near/1.8288:5.0f} |','marked' if m else 'NOT MARKED','|',o.name)
print(n,'of 127 marked')
