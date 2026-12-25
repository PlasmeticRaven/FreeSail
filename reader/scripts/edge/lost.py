# a voyage marked over, then another begun: who loses her? (a) a captain's course, in port at Brest, by orders; (b) the director's order; (c) the player ordering her by the director's hand after an officer let go
from lib import *
from tests.test_brains import put
from tests.test_crews import hove_to_world
S_=lambda w,v:(f'done={v.done} over={v.voyage_over() if hasattr(v,"voyage_over") else "-"} {str(v.plan[:1])[:62]} at {pos(v)} {v.crew and v.crew.shape}')
def port():
    w=hove_to_world(); at=w.ports.ports['brest'].anchorage.position; v=put(w,'merchant brig','britain',at,'bound for Brest','bound for Brest',name='Nancy'); _,crew=K.station_world(w,'Nancy'); h=seat(crew,officer); w.run(180); v.brain._state_entered=-10**6; w.run(600); return w,v,crew,h
w,v,crew,h=port(); print('(a) passage over in Brest, an officer aboard:',S_(w,v)); c=seat(crew,captain); print('   her captain now a model:',T(tools.call(crew,'captain','submit_order',{'text':'shape a course for Falmouth'}),150)); h.stand_down('x',by='its own word'); w.run(4*3600); print('   four hours on',S_(w,v)); c.stand_down('x',by='its own word'); w.run(120); print('   two minutes after the captain stands down:',S_(w,v),'on the sea',v in w.vessels.vessels)
w,v,crew,h=port(); e=w.world_order('ship "Nancy": order shape a course for Falmouth'); print('(b)',T(e,200)); w.run(3*3600); print('   three hours on',S_(w,v)); h.stand_down('x',by='its own word'); w.run(120); print('   the officer lets go:',S_(w,v),'on the sea',v in w.vessels.vessels)
w,v,crew,h=port(); e=w.world_order('ship "Nancy": intent bound for Falmouth'); w.run(1200); print('(c) a new intent:',S_(w,v)); h.stand_down('x',by='its own word'); w.run(120); print('   the officer lets go:',S_(w,v))
