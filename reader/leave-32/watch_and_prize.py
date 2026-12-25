# ruff: noqa
"""Our watch manned while its officer has a prize, and the leave given before he went: played, saved and
opened by both roads. python watch_and_prize.py make|load <dir>"""
import sys, shutil
from pathlib import Path
what,d=sys.argv[1],Path(sys.argv[2]); sys.argv=["x"]; d.mkdir(exist_ok=True)
import joined as J
from freesail.agents import tools
from freesail.core import replay
from freesail.api.session import ship_factory
p=d/"ward.json"
def look(w): return J.st(w)
if what=="make":
    from tests.test_prizes import _frigate
    w=_frigate(7); w.submit("set plain sail"); w.submit("heave to")
    for o in ('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest','ship "X": intent bound for Brest'): w.world_order(o)
    w.run(61); w.world_order('ship "X": order heave to for a watch'); w.run(120); w.world_order('ship "X": order strike the colours'); w.run(5)
    w.world_order("person: Mr Ward comes aboard as officer of the watch"); h=J.seat(w.own); 
    w.submit("you may tack ship"); w.submit("tell the officer to set the royals"); w.run(60); print("before",look(w))
    print(w.submit("take possession of her").kind); w.run(30); print("he is in the prize",look(w))
    o=J.seat(w.own); w.run(30); print("our watch manned",look(w),"may the new one tack",tools.told_order(w.own,J.O,"tack ship"),"set the royals",tools.told_order(w.own,J.O,"set the royals"))
    w.submit("tell the officer to reef the topsails"); w.run(30); print("told anew",look(w)); replay.save_to_file(w,p)
else:
    w,r=replay.load_report(p,ship_factory); q=d/"ward-r.json"; shutil.copy(p,q); print(r.how,look(w),[x[:150] for x in r.words if "eave" in x])
    v,r=replay.load_report(q,ship_factory,replay_anyway=True); print(r.how,look(v),[x[:170] for x in r.words if "part" in x])
