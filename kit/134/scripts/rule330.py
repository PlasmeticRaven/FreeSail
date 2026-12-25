import sys
from freesail.world import chart as C
from freesail import units
from freesail.world.chart import *
import glob,yaml
fs=[]
for p in sorted(glob.glob("data/charts/features/*.yaml")):
    d=yaml.safe_load(open(p)) or {}
    for f in (d.get("features") or [] if isinstance(d,dict) else d):
        if isinstance(f,dict) and "lat_deg" in f:
            g=C.Feature.from_dict(f)
            if g.is_ground: fs.append(g)
from collections import Counter
CAB=units.CABLE
def head(f):
    if f.kind=='island': return 'stands'
    if f.dries_m is not None: return 'dries' if f.dries_m>=0 else 'sunken'
    if f.height_m and f.height_m>0: return 'stands'
    return 'unsaid'
print(len(fs)); t=Counter((f.kind,head(f),'none' if not f.extent_m else ('<cable' if f.extent_m<CAB else '>=')) for f in fs)
for k,v in sorted(t.items()): print(k,v)
for f in fs:
    if f.kind=='drying': print('DRY',f.name,f.extent_m,f.dries_m,f.height_m,'|',f.says[:80])
for f in fs:
    if f.extent_m and f.extent_m<CAB and head(f) in('sunken','unsaid'): print(head(f),f.kind,f.name,f.extent_m,f.dries_m)
for n in ('Blackstone','Homestone','Black Rock','Filgueira','Knap','Laxa'):
    for f in fs:
        if n in f.name: print(n,f.kind,f.name,f.extent_m,f.dries_m,f.height_m,f.depth_fathoms)
