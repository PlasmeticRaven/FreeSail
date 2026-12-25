"""Road F: let go with her marks laid, asleep; joined again asleep; carried west in company; detached asleep."""
import sys, time, pathlib, tempfile
sys.path.insert(0, "tests")
import test_prize_home as T, itertools
from freesail.world import captains as C
from freesail.world.geo import bearing_and_distance as bd, destination
from freesail import units
class F:
    def mktemp(self, n): return pathlib.Path(tempfile.mkdtemp())
path = T.off_falmouth.__wrapped__(F()) if hasattr(T.off_falmouth, "__wrapped__") else T.off_falmouth.__pytest_wrapped__.obj(F())
w, v, cap = T._a_merchant_let_go_and_asleep(path, "Plymouth"); b = v.brain
sq = w.squadrons.commanded_by(w.players.id)
pl = C.Planner(w)
def plan(): return [l[2] if l[0]=="to" else l[0] for l in v.plan]
def see(t):
    print(t, w.clock.tick, "| brain", b.state, "| near", cap.state, cap._business.get("from_company"), [l.words for l in cap.legs[cap.leg_i:]], "|", plan(), f"{v.position.lat_deg:.3f} {v.position.lon_deg:.3f}", "to the player", round(bd(v.position, w.players.position)[1]/1852, 2), v.squadron, flush=True)
see("asleep")
print(w.world_order(f'squadron "{sq.name}": join Nancy', "me").data.get("result")); w.run(180); see("joined asleep")
t0=time.time()
if "sail" in sys.argv:
    w.submit("fill away"); w.submit("steer south west")
    for i in range(6):
        w.run(3600); see(f"hour {i+1}"); print(time.time()-t0)
else:
    w.players._position = destination(w.players.position, 250.0, 22*1852)
    v.position = destination(v.position, 250.0, 22*1852)
    if "judged" in sys.argv: b.state = None
    w.run(600); see("carried west")
print(w.world_order(f'squadron "{sq.name}": detach Nancy', "me").data.get("result")); see("let go asleep"); w.run(180); see("three minutes on")
b._plan(); see("a plan laid"); at=[l[1] for l in v.plan if l[0]=="to"]
print("clear:", pl.clear(v.position, at[0], 0.0, 0.0), [pl.clear(a,c,0.0,0.0) for a,c in itertools.pairwise(at[:-1])])
