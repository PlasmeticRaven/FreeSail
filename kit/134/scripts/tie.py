import sys; sys.path.insert(0,'tests')
from types import SimpleNamespace
import test_business as T
w=T.world_with(None); ports=w.ports.ports
ports["falmouth"].market=ports["plymouth"].market

v=T._trader_in_brest(w); w.ports.ports={i:ports[i] for i in("brest","plymouth","falmouth")}; v.brain.intent.origin=""
v.brain.state="in port"; v.brain._state_entered=0
v.brain._in_port(SimpleNamespace(in_port="brest",tick=10**6))
print(v.brain.intent, v.story[-2:], v.brain.state)
