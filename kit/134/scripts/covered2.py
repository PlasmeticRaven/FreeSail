import sys,os,collections; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail import units
w=T._track_world(); ch=w.chart
fs=[f for f in ch.features.values() if f.head_above_datum_m() is not None]
print(collections.Counter((bool(f.height_m),bool(f.dries_m),bool(f.depth_fathoms),str(f.covered)[:12]) for f in fs))
cov=[f for f in fs if f.covered(99.0)]
d=[(ch.coast_distance(f.position)or(9e9,0))[0]/units.NAUTICAL_MILE for f in cov]
print("can be covered",len(cov),{m:sum(x<=m for x in d) for m in (1,3,5,10)})
