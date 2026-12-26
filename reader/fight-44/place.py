# ruff: noqa
"""Is a Place ever held by a World? Every one alive looked for after each hit and at the end; the checkpoint's own bytes; a checkpoint asked inside the hit. python place.py"""
import sys; sys.argv=[sys.argv[0],"none"]
import gc, fight as F, tempfile, pickletools
from pathlib import Path
from freesail.combat import places, hits, small_arms
from freesail.core import replay
made=[0]; real=places.places_of
def places_of(*a,**k): r=real(*a,**k); made[0]+=len(r); return r
places.places_of=places_of
w=F.game(); seen=[]; d=Path(tempfile.mkdtemp())
while w.clock.tick<2400:
    n=len(F.HURT); w.run(1)
    if len(F.HURT)>n or w.clock.tick%200==0:
        gc.collect(); seen.append(sum(isinstance(o,places.Place) for o in gc.get_objects()))
data=replay.checkpoint_bytes(w); print("Places made",made[0],"| alive after each hit and by the way",seen,"| in the checkpoint's bytes",b"combat.places" in data, b"Place" in data)
# held on purpose: is it refused, or passed unsaid?
w.ship.extra["a_place"]=real(w.ship)[0]
try: p=replay.write_checkpoint(w,d/"x"); replay.read_checkpoint(p); print("held on purpose: read back")
except Exception as e: print("held on purpose:",type(e).__name__,str(e)[:200])
