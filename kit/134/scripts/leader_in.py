"""The commodore comes in and is done with the sea: what his convoy does after."""
import sys
sys.path[:0]=[".","tests"]
from tests.test_squadrons import convoy_world
from freesail.world.geo import bearing_and_distance, destination, Position
w, sq, h = convoy_world()
start = Position(50.2217,-3.6417)
to = destination(start, 200.0, 6*1852.0)
ref = h.position
for m in sq.members:
    v = w.vessels.get(m); b,d = bearing_and_distance(ref, v.position); v.position = destination(to, b, d) if d>1 else to
    if v.brain: v.brain.planned=False; v.brain.state=None; v.brain._plan()
w.run(120)
ships=[w.vessels.get(m) for m in sq.members]
last=None
for i in range(10*12):
    w.run(300)
    s=[(v.name, v in w.vessels.vessels, v.state, round(bearing_and_distance(start,v.position)[1]/1852,1), round(v.speed_kn,1), [l[2] if l[0]=='to' else l[0] for l in v.plan]) for v in ships]
    k=[(x[0],x[1],x[2],str(x[5])) for x in s]
    if k!=last or i%24==0: print(w.clock.tick, sq.commander, sq.members, s); last=k
    if not any(x[1] for x in s): break
