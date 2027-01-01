import sys,os; sys.path.insert(0,os.getcwd())
from tests.test_ports import world_at
from freesail.world.geo import Position,bearing_and_distance,destination
w=world_at({"lat_deg":50.1631,"lon_deg":-5.0345}); p=w.dealings.ports['falmouth']; r=w.chart.feature('black-rock-falmouth'); a,b=p.outer_road.position,p.anchorage.position
def least(a,b):
    g,d=bearing_and_distance(a,b); return min(bearing_and_distance(destination(a,g,d*k/400),r.position)[1] for k in range(401))
m=Position(50+8.8/60,-(5+1.5/60)); print('straight',round(least(a,b)),'by the mark',round(least(a,m)),round(least(m,b)), vars(r).get('extent_m'))
