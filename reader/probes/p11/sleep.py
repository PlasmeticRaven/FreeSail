import sys; sys.path.insert(0,sys.argv[1]); from fleet import *
from tests.test_brains import world_at
from freesail.world import crews
w=world_at(49.5,-5.5); w.run(60); v=fleet(w,1,cap=1)[0]; w.run(130); print("awake",len(crews.crewed(w)),"damage while awake",v.damage)
w.crewed_settings={"cap":0}; w.run(130)
if v.crew is not None and v.crew.awake: crews.demote(w,v)
print("asleep again, nothing fired: damage",v.damage,"struck",v.struck,"| the new line would","FAIL" if v.damage or v.struck else "pass")
