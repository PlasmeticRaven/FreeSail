import sys, traceback
sys.path.insert(0, ".")
import freesail.world.people as P
cls = next(c for c in vars(P).values() if isinstance(c, type) and hasattr(c, "_build")); f = cls._build; seen = []
def g(self, *a, **k):
    if not getattr(self, "_built", False) and len(seen) < 2:
        seen.append(1); print("BUILD at tick", self.world.clock.tick, flush=True)
        for fr in traceback.extract_stack(limit=16)[:-1]: print("   ", fr.filename.split("one2/")[-1].split("topold/")[-1], fr.lineno, fr.name, "|", (fr.line or "")[:90])
    return f(self, *a, **k)
cls._build = g
import tests.test_known_truths as K
w, _, _ = K.the_gate_day(until=1000, saves=())
from freesail.world.movement import _mustered
print("mustered", _mustered(w))
