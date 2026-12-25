"""Every beacon and seamark of the chart, and the nearest danger to each (carried fault 354). Run from a tree."""
import sys,os; sys.path[:0]=[os.getcwd()]
from freesail.world.chart import load_chart, DANGER_KINDS
from freesail.world.geo import bearing_and_distance as bd
import collections
import freesail.world.chart as C
ch=load_chart(sys.argv[1] if len(sys.argv)>1 else "atlantic-east")
fs=list(ch.features.values()) if isinstance(ch.features,dict) else list(ch.features)
print(len(fs),collections.Counter(f.kind for f in fs).most_common(40))
D=[f for f in fs if f.is_ground]
for b in fs:
    if b.kind!="beacon": continue
    d,n=min(((bd(b.position,f.position)[1],f) for f in D),key=lambda t:t[0])
    print(b.id,"|",b.name,"| h",b.height_m,"| lit",bool(b.lit),"| nearest",n.id,n.kind,round(d),"m, extent",n.extent_m,"| from",b.since if hasattr(b,'since') else '')
