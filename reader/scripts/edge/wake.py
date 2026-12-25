# a voyage over under an officer; she is woken (somebody near) and sleeps again; the officer lets go before or after: does she go? at sea and in port
from lib import *
from tests.test_brains import put
from tests.test_crews import hove_to_world
S_=lambda w,v:(f'done={v.done} over={v.voyage_over()} iover={v.brain and v.brain.intent and getattr(v.brain.intent,"over","-")} state={v.brain and v.brain.state} plan {str(v.plan[:1])[:70]} at {pos(v)} {v.crew and v.crew.shape}')
for where in('at sea','in port'):
  for order in('no waking','woken, asleep, let go','woken, let go, asleep','near us, let go, we leave'):
    w=hove_to_world(); at=w.ports.ports['brest'].anchorage.position if where=='in port' else '49 10 N 6 20 W'
    v=put(w,'merchant brig','britain',at,'bound for Brest' if where=='in port' else 'bound for Falmouth','bound for Brest' if where=='in port' else 'bound for Falmouth',name='Nancy'); _,crew=K.station_world(w,'Nancy'); h=seat(crew,officer); w.run(180)
    if where=='in port': v.brain._state_entered=-10**6
    else: v.plan=[('to',v.position.advanced(180.0,0.2*1852.0),'the mark')]
    w.run(900); print('==',where,'|',order,'\n   over:',S_(w,v))
    if order.startswith('woken'):
        K.promote(w,v); w.run(20); print('   woken:',S_(w,v))
        if 'let go, asleep' in order: h.stand_down('x',by='its own word'); w.run(20)
        K.demote(w,v); w.run(300); print('   asleep:',S_(w,v))
    if order.startswith('near') :
        if where=='in port': continue
        old=v.position; v.position=w.position.advanced(0.0,1500.0); w.run(300); print('   near:',S_(w,v)); h.stand_down('x',by='its own word'); w.run(600); print('   let go near:',S_(w,v)); 
        v.crew and setattr(v.crew,'_position',old); v.position=old; w.run(300); print('   far again:',S_(w,v))
    if not h.agent.released: h.stand_down('x',by='its own word')
    w.run(600); print('   10 min after:',S_(w,v)); w.run(3*3600); print('   3 h after:',S_(w,v))
