from lib import *
s,a,b,h,k,f,hrs=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6]),float(sys.argv[7])
import random
for tow in (0,1):
    w=mk(s,(a,b),h,k,f); w.run(5); print('## tow' if tow else '## alone',s,a,b,h,k,f); p0=w.position
    if tow: q(w,'tow her with the boat')
    d0=w.ship.hull.spec.draught_m
    for i in range(int(hrs*6)):
        w.run(600); p=w.position; B,d=bearing_and_distance(p0,p); x=w.chart.depth_at(p); print(f'   {w.clock.tick//60:4d}m tide {w.tide_height_m:.2f} water under her {x+w.tide_height_m:.2f} (she draws {d0}) aground {w.ground.aground} moved {d:.0f}m {B:.0f} drawn {w.ground.drawn} hard {w.ground.hard_on}')
    log(w,0)
