# run in a tree: every port's anchorage: mark, figure, water; and the other spots
import sys,os,json; sys.path.insert(0,os.getcwd())
from freesail import units
from freesail.world.chart import load_chart
from freesail.world.ports import load_port, port_files
c=load_chart('atlantic-east'); out={}
for k,p in port_files().items():
    P=load_port(p,c); s=P.anchorage; f=c.feature(s.feature_id) if s.feature_id else None
    out[k]=dict(at=(s.position.lat_deg,s.position.lon_deg),fid=s.feature_id,fig=f and f.depth_fathoms,water=c.depth_at(s.position)/units.FATHOM,spots={n:(getattr(P,n).position.lat_deg,getattr(P,n).position.lon_deg) for n in('outer_road','mooring') if getattr(P,n,None)})
json.dump(out,open(sys.argv[1],'w'))
