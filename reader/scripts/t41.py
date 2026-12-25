"""The test changed in 8add0d5f: what is said, save by save."""
import json, pathlib, tempfile, copy
from tests import test_ship_not_there as T
from freesail.core import replay
from freesail.api.session import ship_factory
raw=T.in_the_launch.__wrapped__() if hasattr(T.in_the_launch,"__wrapped__") else None
if raw is None:
    from tests.test_crews import hove_to_world
    w=hove_to_world(); w.run(30); w.submit("go to the launch"); b=w.own; w.run(30); T._seated(b,T.officer(T.EVERY,world=b),T.call("journal",note="In the launch.")); w.run(120); raw=json.loads(json.dumps(w.save()))
print("his_moves",raw["his_moves"],"player_in",raw.get("player_in"),"foundered",raw.get("first_ship_foundered"))
def strip(d,marks=False,moves=False,rest=False):
    d=copy.deepcopy(d)
    if marks:
        for bl in [d,*d["hulls"],*(d.get("hull_logs") or [])]:
            for k in ("log_marks","log_ticks","log_end"): bl.pop(k,None)
    if moves: d.pop("his_moves",None)
    if rest: d.pop("player_in",None); d.pop("first_ship_foundered",None)
    return d
for form in T.FORMS:
    d=T._without(raw,form,"go to the launch")
    for tag,k in (("a save of now",{}),("marks out only (the old test's save)",dict(marks=1)),("marks and moves out (the test now)",dict(marks=1,moves=1)),("all of it out (truly of that age)",dict(marks=1,moves=1,rest=1)),("moves out only",dict(moves=1))):
        w,r=T._loaded(strip(d,**k),pathlib.Path(tempfile.mkdtemp())); print("==",form,"|",tag,"| followed",w.followed); [print("     -",x) for x in r.words if "written by another" not in x and "no checkpoint" not in x]
