"""V67: a name nobody has made out, asked while a sail is in sight, and while she is shut in. from a tree's root."""
import sys; sys.path[:0]=["."]
from tests.test_sight import _Scene,OFF_THE_POINT,BEHIND_IT
c=_Scene(); w=c.w; print("her name",c.brig.name)
for where,n in ((OFF_THE_POINT,2),(BEHIND_IT,1)):
    c.minutes(where,n); print("== in sight" if c.look.shut_in_words(w)=="" else "== shut in")
    for o in (f"where is the {c.brig.name}","where is the Victory","where is the Harpy","the bearing of the Victory",f"the bearing of the {c.brig.name}","give chase to the Victory","hail the Victory","where is Victory","where is the spaniard","where is the Spanish frigate","where is the brig","where is the large ship"):
        try: t=w.submit(o).text
        except Exception as x: t=f"{type(x).__name__} {x}"
        print(f"   {o:32s} {t[:200]}",flush=True)
