# how many ports a captain can be told to blockade (the order's own test), and the roads of the step with no depth to compare
import sys,os,json; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
c=load_chart('atlantic-east'); n=[]; step='algiers almeria cartagena ivica malaga morlaix oran palma st-helier st-marys syracuse tangier trapani'.split(); nd=[]
for k,f in port_files().items():
    p=load_port(f,c); s=dict(getattr(p,'blockade_station',None) or {}); i=str(s.get('feature') or getattr(p.outer_road,'feature_id','') or '')
    if i and c.feature(i) is not None: n.append(k)
    o=p.outer_road; g=c.feature(o.feature_id) if o.feature_id else None
    if k in step and (o.depth_m is None or g is None or g.depth_fathoms is None): nd.append(k)
print(len(n),'can be blockaded; not:',sorted(set(port_files())-set(n))); print(len(nd),'of the step with no depth to compare',nd)
