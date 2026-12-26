# ruff: noqa
"""Whose stream the lot is, for each ship struck. python lotof.py"""
import sys; sys.argv=[sys.argv[0],"none"]
import fight as F
from freesail.combat import hits
real=hits._lot
def _lot(ship,world,keeper,tick):
    r=real(ship,world,keeper,tick); w=F.NOW[0]; print("tick",tick,ship.name,"world",type(world).__name__,"its rng is the game's",getattr(world,"rng",None) is w.rng,"streams of it",world.rng.stream_names() if world is not None else None,"| the lot is a stream of it", world is not None and r is world.rng.stream("casualties")); return r
hits._lot=_lot
w=F.game(); w.run(2200); print({str(k):(type(h).__name__,h.rng is w.rng if hasattr(h,"rng") else None, h.rng.stream_names() if hasattr(h,"rng") else None) for k,h in w.hulls.items()})
