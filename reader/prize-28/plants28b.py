# ruff: noqa
"""The mends of be842a78 undone one by one: python plants28b.py <letter> <copy>."""
import sys
n,d=sys.argv[1:]; Q="freesail/world/squadrons.py"; C="freesail/world/captains.py"
P={"B":(Q,'            why = self._own_way_in(world, m, body)','            why = ""'),
"G":(Q,'!= IN_COMPANY or _held(body):','!= IN_COMPANY:'),
"H":(Q,'                self._tell_whoever_holds_her(world, m, body)','                pass'),
"I":(C,'        if self.held:\n            told = "We are','        if False:\n            told = "We are'),
"J":(Q,"                self.made[f\"told land {vid}\"] = int(world.clock.tick)\n",""),
"K":(C,"            self._business[\"parted\"] = True  # hers to act on when she is his again (`tick`)\n","")}
f,o,r=P[n]; p=f"{d}/{f}"; s=open(p).read(); assert s.count(o)==1,(n,s.count(o)); open(p,"w").write(s.replace(o,r))
