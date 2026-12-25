# the new course after the voyage: every order of letting go; saved under way by every road; then she arrives, or it runs out at sea, nobody in her
from lib import *
from tests.test_brains import put
from tests.test_crews import hove_to_world
S_=lambda w,v:(f'done={v.done} over={getattr(v,"voyage_over",lambda:"-")()} plan {str(v.plan[:1])[:60]} at {pos(v)} ')
for where in('in port','at sea'):
  for last in('captain','officer'):
    w=hove_to_world(); v=put(w,'merchant brig','britain',w.ports.ports['brest'].anchorage.position if where=='in port' else '49 10 N 6 20 W',*(['bound for Brest' if where=='in port' else 'bound for Falmouth']*2),name='Nancy'); _,crew=K.station_world(w,'Nancy'); h=seat(crew,officer); w.run(180)
    if where=='in port': v.brain._state_entered=-10**6
    else: v.plan=[('to',v.position.advanced(180.0,0.2*1852.0),'the mark')]
    w.run(900); a=S_(w,v); c=seat(crew,captain); r=T(crew.submit('shape a course for Falmouth',actor='the captain'),60); w.run(1800); f,l=(h,c) if last=='captain' else(c,h); f.stand_down('x',by='its own word'); w.run(1800); l.stand_down('x',by='its own word'); w.run(3600)
    print('==',where,last,'last |',a,'|',r,'\n   an hour after the last:',S_(w,v))
    if last=='captain':
        n=0
        while not v.done and n<72: w.run(1800); n+=1
        print('   left to sail:',n/2,'h',S_(w,v),'| log of ours naming her:',[T(e,90) for e in w.log if 'Nancy' in e.text][-3:])
    else:
        v.plan=[('to',v.position.advanced(90.0,1852.0),'a mark')]; w.run(3600); print('   her course run out at sea:',S_(w,v))
