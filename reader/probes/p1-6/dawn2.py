# natural: she hauls down at sunset beyond reading, is closed in the night, hoists at sunrise by the hour
import sys,copy; sys.path.insert(0,".")
from tests.test_signals import _with_a_french_cutter
from freesail.world import signals as S
from freesail.api import readings
w,v,e=_with_a_french_cutter(20,3)
near=e.position if hasattr(e,"position") else None
look=w.lookout; read=type(look)._colours_changed
look._colours_changed=lambda ves,fid,l: read(look,ves,fid,1)   # too far off to read her colours until night
w.run(600)
look.__dict__.pop("_colours_changed")
w.run(120)
c=S.locker_of(e.ship).colours
print("night",w.daylight,c.state,S.down_by_the_hour(c),"said",look._colours_said, "nation kept",getattr(look,"_colours_nation",None))
n=len(w.log); S.colours_by_the_hour(e,rising=True); w.run(120)
for x in list(w.log)[n:]: print("  ",x.severity.value,x.kind,x.text)
for k in ("her colours change","she hoists her colours","she hauls down her colours"):
    ev=readings.EVENTS.get(k); print(k, ev and [x.text for x in list(w.log)[n:] if x.kind==ev.kind and ev.test(x.data)])
