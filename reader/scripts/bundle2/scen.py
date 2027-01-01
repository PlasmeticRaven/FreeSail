import sys,os,json; sys.path.insert(0,os.getcwd())
from tests.test_captain import scenario_world
n,h,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
w=scenario_world(f'data/scenarios/{n}.yaml')
f=f'data/scenarios/{n}.orders'
L=[]
try:
    w.run(int(h*3600))
except Exception as e: L.append(f'STOPPED {type(e).__name__} {e} at {w.clock.tick}')
def dump(x,who): L.extend(f'{who}|{e.tick}|{e.kind}|{e.text}' for e in x.log)
dump(w,'us')
for v in w.vessels.vessels:
    if v.crew is not None: dump(v.crew,v.name)
L.append(f'END {w.clock.tick} {w.position.lat_deg:.5f} {w.position.lon_deg:.5f} '+' '.join(f'{v.name}:{v.position.lat_deg:.4f},{v.position.lon_deg:.4f}' for v in w.vessels.vessels))
open(out,'w').write('\n'.join(L))
