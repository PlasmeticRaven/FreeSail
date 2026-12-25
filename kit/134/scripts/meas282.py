import sys,os; sys.path.insert(0,os.getcwd())
from tests.test_crews import *
from tests.test_crews import _asleep
w=hove_to_world(); b=put(w,"merchant brig","britain","49 33 N 5 30 W","bound for Falmouth","bound for Falmouth"); w.run(61); crew=b.crew
out=lambda: round(nm_between(crew.navigation.account_now(),crew.position),3)
print("first",out())
for _ in range(2):
    w.run(600); _asleep(w,b); n=crew.navigation._n; w.run(3600); b.position=w.position.advanced(0.0,3.0*units.NAUTICAL_MILE); w.run(61); a=out(); w.run(600); print("woken: pegged",n,crew.shape,a,"ten min",out(),w.clock.ship_time.time(),flush=True)
