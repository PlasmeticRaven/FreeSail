# a voyage over under an officer, and then: a captain's station taken and let go; the player close by; the player's own ship with nobody in her
from lib import *
from tests.test_brains import put
from tests.test_crews import hove_to_world
def over(where='49 10 N 6 20 W',goal='bound for Falmouth'):
    w=hove_to_world(); v=put(w,'merchant brig','britain',where,goal,goal,name='Nancy'); _,crew=K.station_world(w,'Nancy'); h=seat(crew,officer); w.run(60); v.plan=[('to',v.position.advanced(180.0,0.2*1852),'the mark')]; w.run(1200); return w,v,crew,h
S_=lambda w,v:(f'done={v.done} over={v.voyage_over() if hasattr(v,"voyage_over") else "-"} plan {str(v.plan[:1])[:70]} at {pos(v)} shape {v.crew and v.crew.shape}')
w,v,crew,h=over(); print('1. over under an officer:',S_(w,v)); c=seat(crew,captain); w.run(60); print('   a captain seated:',S_(w,v)); print('  ',T(tools.call(crew,'captain','submit_order',{'text':'shape a course for Falmouth'}),200)); w.run(3600); print('   an hour on:',S_(w,v),v.brain.intent.words,v.brain.state)
c.stand_down('x',by='its own word'); w.run(120); print('   the captain lets go, the officer there:',S_(w,v),v.brain.intent.words); w.run(3600); print('   an hour:',S_(w,v)); h.stand_down('x',by='its own word'); w.run(180); print('   the officer lets go:',S_(w,v))
w,v,crew,h=over(); c=seat(crew,captain); tools.call(crew,'captain','submit_order',{'text':'shape a course for Falmouth'}); h.stand_down('x',by='its own word'); w.run(3600); a=S_(w,v); c.stand_down('x',by='its own word'); w.run(180); print('2. the officer gone first, under way for Falmouth by the captain:',a,'\n   the captain lets go:',S_(w,v))
w,v,crew,h=over(); w.run(60); v.position=w.position.advanced(0.0,1500.0); w.run(120); print('3. brought near us:',S_(w,v),'in sight',[T(x,80) for x in [w.submit('the strangers')]]); n=len(w.log); h.stand_down('x',by='its own word'); w.run(300); print('   the officer lets go in our sight:',S_(w,v),v in w.vessels.vessels,[T(e,110) for e in list(w.log)[n:]][:6],T(w.submit('the strangers'),120))
