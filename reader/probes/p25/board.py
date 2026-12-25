# the same ship let go on each board, by the mend's own rule: where she is hour by hour, and whether she is over the land
import sys; sys.path.insert(0,'.')
from tests.test_squadrons import convoy_world
from freesail.world import squadrons as Q
from freesail.world.geo import bearing_and_distance
B=float(sys.argv[1]); w,sq,h=convoy_world(); 
w.wind.__dict__.get('x')
import freesail.world.ships as SH
SH.Vessel._wind_at=lambda self,world:(45.0,12*0.514444)
w.run(180); v=w.vessels.get(sq.members[2]); v.position=type(v.position)(49.62,-5.20); v.tack=B; sq.leave(w,v.id,'let go'); print('board',B,'plan',v.plan[-1][-1],'tack after',v.tack,flush=True)
v.crew=None
last=None
for i in range(1,31):
    for _ in range(60): v.tick(w,60.0)
    b,d=bearing_and_distance(v.position,type(v.position)(50.2217,-3.6417)); land=''
    try: land=w.chart.is_land(v.position)
    except Exception as e:
        try: land=w.chart.depth_at(v.position)
        except Exception as e2: land=type(e2).__name__
    print(i,'h',f'{v.position.lat_deg:.3f} {v.position.lon_deg:.3f}',round(v.heading_deg),'tack',v.tack,round(d/1852,1),'nm','land/depth',land,'done',v.done,flush=True)
    if v.done: break
