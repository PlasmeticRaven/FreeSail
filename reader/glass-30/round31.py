import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.lookout import estimate_words as E, read_sail_words as R
bad={}; seen=set()
for m in range(30,60000,7):
    t=E(float(m)); seen.add(t); s=R(f'the brig bearing NE, distant {t}')
    if s is None or s.distance_m is None or E(s.distance_m)!=t: bad.setdefault(t,(m,s and s.distance_m,s and s.distance_m and E(s.distance_m)))
print(len(seen),'estimates; not read back as said:',bad); print(sorted(seen)[:40])
