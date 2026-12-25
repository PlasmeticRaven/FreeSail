import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from lay import *
for i in sys.argv[1:]:
    f=c.features[i]; h=f.head_above_datum_m(); lo,hi=R.tide_span(tide,f.position); print(i,f.kind,'extent',f.extent_m,'head above datum',h,'depth_fm',f.depth_fathoms,'span',round(lo,1),round(hi,1),'chart depth at it',round(c.depth_at(f.position) or 0,1),'|',str(f.says)[:200])
