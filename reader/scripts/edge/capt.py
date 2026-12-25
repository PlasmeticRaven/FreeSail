# the voyage's end under a seated captain, in port, then let go
from lib import *
from tests.test_brains import put
from tests.test_crews import hove_to_world
w=hove_to_world(); at=w.ports.ports['brest'].anchorage.position; v=put(w,'merchant brig','britain',at,'bound for Brest','bound for Brest',name='Nancy'); _,crew=K.station_world(w,'Nancy'); h=seat(crew,captain); w.run(180); v.brain._state_entered=-10**6; w.run(600); print('captain held',v.done,v.brain.intent.done,v.plan[:1]); h.stand_down('x',by='its own word'); v.brain._state_entered=-10**6; w.run(1200); print('let go',v.done,v.plan[:1],pos(v))
