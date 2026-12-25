# every name either tree's chart answers to: the same mark, the same place? and 7-1117's counts by my own reckoning
import sys,os; sys.path.insert(0,os.getcwd())
import json
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
c=load_chart('atlantic-east'); F=c.features; names=set()
for f in F.values():
    names|={f.name,f.id,str(getattr(f,'modern','') or '')}|set(getattr(f,'aliases',()) or ())
names.discard('')
o={}
for n in names:
    for fn in ('feature','find_feature'):
        g=getattr(c,fn)(n); o[fn+':'+n]=g and [g.id,round(g.position.lat_deg,5),round(g.position.lon_deg,5)]
un=[];nd=[]
for k,p in port_files().items():
    q=load_port(p,c)
    m=q.mooring
    if m is not None and not (m.feature_id and c.feature(m.feature_id)) and c.find_feature(m.name) is None: un.append((k,m.name))
    for s,w in((q.anchorage,'anchorage'),(q.outer_road,'outer_road')):
        g=c.feature(s.feature_id) if s.feature_id else c.find_feature(s.name)
        if s.depth_m is None or g is None or g.depth_fathoms is None: nd.append((k,w,'file' if s.depth_m is None else '','mark' if g is None or g.depth_fathoms is None else ''))
json.dump(o,open(sys.argv[1],'w')); print(len(F),'marks',len(o),'names asked; moorings the chart has not',len(un),'; no depth to compare',len(nd)); print(un); print(nd)
