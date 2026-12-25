# a captain's `steer north` off Falmouth, far off, and the captain lets go: does she sail over the land?
from lib import *
from tests.test_brains import put
from tests.test_crews import hove_to_world
w=hove_to_world(); v=put(w,'merchant brig','britain','49 10 N 6 20 W','bound for Falmouth','bound for Falmouth',name='Nancy'); _,crew=K.station_world(w,'Nancy'); c=seat(crew,captain); v.position=Position(50.05,-5.0); print(T(crew.submit('steer north',actor='the captain'),80)); w.run(300); c.stand_down('x',by='its own word')
for k in range(5): w.run(3600); print(k+1,'h',pos(v),str(v.plan[:1])[:70],'done',v.done,[T(e,60) for e in crew.log if e.kind=='plan.danger'][-1:])
