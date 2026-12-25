# ruff: noqa
"""The mends of e04a1ae2 undone one by one: python plants28.py <letter> <copy>."""
import sys
n,d=sys.argv[1:]; Q="freesail/world/squadrons.py"; C="freesail/world/captains.py"; W="freesail/world/water.py"
P={"A":(Q,"                    captain.leave_company()","                    pass"),
"B":(Q,'            why = self._own_way_in(world, m, body)','            why = ""'),
"C":(C,"                self._put_off_the_lead()\n",""),
"D":(Q,"            if not s.others():\n                lines.extend(s._sent_in(world))","            if not s.others():\n                pass"),
"E":(C,'let_go = self._business.get("from_company") if same_port else None','let_go = None'),
"F":(W,'if is_prize(vessel) and record_of(vessel).get("captor") == players_id(parent):','if False:')}
f,o,r=P[n]; p=f"{d}/{f}"; s=open(p).read(); assert s.count(o)==1,(n,s.count(o)); open(p,"w").write(s.replace(o,r))
