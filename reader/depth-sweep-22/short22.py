# the list of 7-1126: water, figure, and what the pilot's source says; and every port near the edge of the rule
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
c=load_chart('atlantic-east')
for k,p in port_files().items():
    s=load_port(p,c).anchorage; f=c.feature(s.feature_id) if s.feature_id else None
    if f is None or f.depth_fathoms is None: continue
    w=c.depth_at(s.position)/1.8288; d=f.depth_fathoms
    if d-w>max(1,d/4): print('SHORT',k,d,'%.1f'%w,'|',str(f.source)[:330].replace('\n',' '))
    elif d-w>max(1,d/4)*0.8: print('  near',k,d,'%.1f'%w)
