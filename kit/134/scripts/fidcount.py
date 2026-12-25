import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
w=T._track_world(); ch=w.chart
P=w.dealings.ports; print(len(P))
for what in ("anchorage","outer_road","mooring"):
    no=[k for k,p in sorted(P.items()) if not getattr(getattr(p,what),"feature_id","")]
    print(what,"no feature id:",len(no),no[:20], "of them a feature by the name:",[k for k in no if ch.find_feature(getattr(P[k],what).name) is not None])
