# a French stranger first made out in the night with no colours up; the sun rises
import sys; sys.path.insert(0,".")
from tests.test_signals import _with_a_french_cutter, _seen_of_her_colours
from freesail.world import signals as S
from freesail.api import readings
w,v,e=_with_a_french_cutter(2,30)
w.run(300)
c=S.locker_of(e.ship).colours
print("night: hers",c.state,c.nation,"down by the hour",S.down_by_the_hour(c), "began", e.__dict__.get("began_in", getattr(e,"began_in",None)))
print("made out:",[ (x.severity.value,x.kind,x.text) for x in w.log if "lookout" in x.kind or "sail" in x.kind or x.actor=="lookout"])
S.set_colours(c,w.nations,"none","france",1); c.by_hour,c.hour_state=1,"shown"
w.lookout.__dict__.pop("_colours_said",None); w.lookout.__dict__.pop("_colours_nation",None)
w.run(120)
n=len(w.log)
S.colours_by_the_hour(e,rising=True)
w.run(120)
print("at sunrise:")
for x in list(w.log)[n:]: print("  ",x.severity.value,x.kind,x.text,x.data.get("nation"))
