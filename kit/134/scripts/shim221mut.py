"""One part of the must's mend taken out: MUT=1..7"""
import os
from freesail.world.brains import FarCaptain as F
from freesail.world.captains import Captain as K
n = int(os.environ["MUT"]); told, joined = K.told_asleep, K.of_a_set_asleep
def keep(names):
    def f(self, intent, words):
        was = {k: getattr(self, k) for k in names}
        told(self, intent, words)
        for k, v in was.items(): setattr(self, k, v)
    return f
if n == 1: K.told_asleep = keep(["legs", "leg_i"])
if n == 2: K.told_asleep = keep(["_business"])
if n == 3: K.told_asleep = keep(["_departing"])
if n == 4: K.told_asleep = keep(["intent"])
if n == 5: K.of_a_set_asleep = lambda self: None
if n == 6:
    def f(self):
        s = self.state; joined(self); self.state = s
    K.of_a_set_asleep = f
if n == 7:
    def f(self, intent, words):
        told(self, intent, words); self._business = {}
    K.told_asleep = f
if n == 8:  # told awake too
    F._captain_asleep = lambda self: getattr(getattr(self.vessel, "crew", None), "captain", None)
