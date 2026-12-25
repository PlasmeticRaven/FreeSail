# every port: the anchorage's depth by the file against the chart's own water there (fathoms at the datum, and with half the tide)
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.tide import load_tide; from freesail.world import regimes as R
c=load_chart('atlantic-east'); t=load_tide(); n=0; out=[]
for k,f in port_files().items():
    p=load_port(f,c); a=p.anchorage; d=c.depth_at(a.position)
    if d is None or a.depth_m is None: continue
    lo,hi=R.tide_span(t,a.position); n+=1; w=(d+(lo+hi)/2)/1.8288; g=a.depth_m/1.8288
    if w>g+2: out.append((round(w-g-2,1),k,round(g,1),round(d/1.8288,1),round(w,1)))
print(n,'ports with a depth on file; at half tide more water at the anchorage than the file and two fathoms:',len(out))
for x in sorted(out,reverse=True): print('  %-18s file %.1f, chart at the datum %.1f, at half tide %.1f (over by %.1f)'%(x[1],x[2],x[3],x[4],x[0]))
