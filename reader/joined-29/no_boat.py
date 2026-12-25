# ruff: noqa
"""An older save (made on the trunk) in which our officer, with leave, or our captain, or the visiting
officer, was left 'in the boat' and in none: opened, the words heard first and then the man put aboard;
and the two done the other way round. python no_boat.py <old dir>"""
import sys
d=sys.argv[1]; sys.argv=["x"]
import joined as J
from freesail.core import replay
from freesail.world import movement as M, reports
for n,who in (("off_home","off"),("off_visiting","off"),("cap_home","cap")):
    for order in ("heard, aboard","aboard, heard"):
        _,w=replay.read_checkpoint(f"{d}/{n}.checkpoint"); us=w.first_hull
        p=next(q for q in w.registry.persons() if q.name==("Mr Pearce" if who=="off" else us.people.captain.name)); p.hull,p.where=None,"boat"
        out=[]
        for step in order.split(", "): out+=reports.heard_at_load(w) if step=="heard" else M.in_no_boat_at_load(w)
        print(n,who,"|",order,"|",J.st(w),"|",[x[:130] for x in out],"| he is",p.hull,p.where)
