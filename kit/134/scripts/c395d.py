import sys, pathlib, tempfile
sys.path[:0] = [".", "tests"]
import test_prize_home as T
class F:
    def mktemp(self, n): return pathlib.Path(tempfile.mkdtemp())
f = T.off_falmouth
path = (f.__wrapped__ if hasattr(f, "__wrapped__") else f.__pytest_wrapped__.obj)(F())
w, sq, v, cap = T._a_merchant_let_go(path); b = v.brain
T._ordered(w, f'squadron "{sq.name}": join Nancy'); w.run(180); T._asleep(w, v); w.run(125)
print(w.clock.tick, w.clock.ship_time.second, b.state, v.plan)
T._ordered(w, f'squadron "{sq.name}": detach Nancy')
print("after", b.state, b.planned, v.plan, b.last_judged)
import freesail.world.brains as B
ot=B.FarCaptain.tick
def tick(self):
    r=ot(self)
    if self.vessel is v: print(" brain", w.clock.tick, self.state, self.planned, v.plan, self.last_judged)
    return r
B.FarCaptain.tick=tick
for i in range(130):
    w.run(1)
    s=(v.done, v in w.vessels.vessels, str(v.plan)[:60])
    if s!=globals().get("l"): l=s; print(w.clock.tick, s)
