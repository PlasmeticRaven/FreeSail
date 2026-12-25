"""As paceplug2, for truth 51's floor in two other tests."""
import hashlib, os
import freesail.world.crews as K
from freesail.core import world as W
calls = {"to_full": 0}; worlds = []
old = K._to_full
def wrap(*a, **k):
    calls["to_full"] += 1; return old(*a, **k)
K._to_full = wrap
class Floor(float):
    def __le__(self, other):
        h = hashlib.sha256(repr([(w.clock.tick, repr(w.position), len(list(w.log))) for w in worlds]).encode()).hexdigest()[:12]
        with open(os.environ["PACE_OUT"], "a") as f:
            f.write(f"{os.environ['PACE_TAG']}\t{os.environ.get('PYTEST_CURRENT_TEST','').split('::')[-1][:45]}\t{float(other):.0f}\tto_full {calls['to_full']}\tworlds {len(worlds)} ends {h}\n")
        worlds.clear(); calls["to_full"] = 0
        return float(self) <= other
def pytest_collection_modifyitems(items):
    for it in items:
        v = getattr(it.module, "BUILD_MACHINE_FLOOR", None)
        if v is not None and not isinstance(v, Floor): it.module.BUILD_MACHINE_FLOOR = Floor(v)
oi = W.World.__init__
def init(self, *a, **k):
    oi(self, *a, **k); worlds.append(self)
W.World.__init__ = init
