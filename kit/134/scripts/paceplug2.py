"""7-196 alone: its figure written down passed or failed, the calls of the changed function counted,
and the end of its world said, so that two trees can be laid beside each other. No test is changed."""
import hashlib, os, time
import freesail.world.crews as K
from freesail.core import world as W
calls = {"to_full": 0}; worlds = []
old = K._to_full
def wrap(*a, **k):
    calls["to_full"] += 1; return old(*a, **k)
K._to_full = wrap
class Floor(float):
    def __le__(self, other):
        s = []
        for w in worlds:
            s.append((w.clock.tick, repr(w.position), len(list(w.log))))
        h = hashlib.sha256(repr(s).encode()).hexdigest()[:12]
        with open(os.environ["PACE_OUT"], "a") as f:
            f.write(f"{float(other):.2f}\tto_full {calls['to_full']}\tworlds {len(worlds)} ends {h}\tcpu {time.process_time():.1f}\n")
        return float(self) <= other
K.CREWED_FLOOR_TICKS_S = Floor(K.CREWED_FLOOR_TICKS_S)
oi = W.World.__init__
def init(self, *a, **k):
    oi(self, *a, **k); worlds.append(self)
W.World.__init__ = init
