# ruff: noqa
"""433's must, the least mend: a captain away who has given no order is stood in for, as in play. python trial_mend36.py <copy>"""
import sys
p=f"{sys.argv[1]}/freesail/world/movement.py"; s=open(p).read()
o="        h._sync_captain()\n        said = ("
n="        h._sync_captain()\n        cap.stand_in = not h.agent.deck  # one away is told of by another road, which leaves it\n        said = ("
assert s.count(o)==1; open(p,"w").write(s.replace(o,n))
