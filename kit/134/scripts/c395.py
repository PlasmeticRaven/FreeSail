import sys, pathlib, tempfile
sys.path.insert(0, "tests")
import test_prize_home as T
class F:
    def mktemp(self, n): return pathlib.Path(tempfile.mkdtemp())
f = T.off_falmouth
path = (f.__wrapped__ if hasattr(f, "__wrapped__") else f.__pytest_wrapped__.obj)(F())
w, sq, v, cap = T._a_merchant_let_go(path); b = v.brain
T._asleep(w, v)
T._ordered(w, f'squadron "{sq.name}": join Nancy'); b.state = None; w.run(300)
print(w.clock.tick, b.state, v.plan, v.squadron, b.last_judged, v.goal, b.intent.words)
import freesail.world.ships as SH
ot = SH.Vessel.tick; 
road = sys.argv[1]
if road == "order": T._ordered(w, f'squadron "{sq.name}": detach Nancy')
elif road == "dissolved": T._ordered(w, f'squadron "{sq.name}": dissolve')
elif road == "signal": v.under_orders_of = ""; v.crew.under_orders_of = ""
print("at once", b.state, b.planned, v.plan, v.state, b.last_judged, v.done, v.station_held(), v.kept_hull())
for i in range(130):
    w.run(1)
    if i in (0,1,20,58,59,60,61,62,120,121) : print(w.clock.tick, b.state, b.planned, [l[0] if l[0]!="to" else l[2] for l in v.plan], v.state, b.last_judged, "done", v.done, "in the sea", v in w.vessels.vessels)
