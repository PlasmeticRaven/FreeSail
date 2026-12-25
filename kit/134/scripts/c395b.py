import sys, pathlib, tempfile
sys.path.insert(0, "tests")
import test_prize_home as T
class F:
    def mktemp(self, n): return pathlib.Path(tempfile.mkdtemp())
f = T.off_falmouth
path = (f.__wrapped__ if hasattr(f, "__wrapped__") else f.__pytest_wrapped__.obj)(F())
w, prize, sq = T._read(path); v = prize.vessel; b = v.brain
T._asleep(w, v); w.run(240)
print(w.clock.tick, b.state, v.plan, v.squadron, prize.captain.state, str(prize.id) in sq.members)
from freesail.world.geo import Position
port = w.dealings.ports["falmouth"]; road = port.outer_road.position
if sys.argv[1] == "in":
    w.players._position = Position(port.anchorage.position.lat_deg, port.anchorage.position.lon_deg)
else:
    near = Position(road.lat_deg - 5.5/60, road.lon_deg)
    w.players._position = near; v.position = Position(near.lat_deg, near.lon_deg + 0.004); prize._position = v.position; prize.navigation.set_reckoning(v.position)
print("brought", v.position, v.plan)
for i in range(300):
    w.run(1)
    if i in (0,1,20,58,59,60,61,62,120,121,298) : print(w.clock.tick, b.state, b.planned, [l[0] if l[0]!="to" else l[2] for l in v.plan], v.squadron, prize.captain.let_go_for("falmouth"), "done", v.done, "in the sea", v in w.vessels.vessels)
print([e.text for e in w.log if e.kind.startswith("squadron")][-3:])
