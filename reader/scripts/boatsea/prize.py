from lib import *
from dataclasses import replace
def setsea(w,state):
    s=w.__dict__['_own'].sea; r=type(s).reading; s.reading=lambda: replace(r(s),state=state,words=f'a {state} sea')
from tests.test_brains import put as P
def go(before,after,off=.35):
    w,h=make([(0,12),(30,20)],consort=None); o=destination(w.position,90.0,off*1852); v=P(w,'merchant brig','france',{'lat_deg':o.lat_deg,'lon_deg':o.lon_deg},'bound for Brest',intent='bound for Brest',name='Marie'); w.run(120); v.crew.submit('heave to'); w.run(200); v.crew.submit('strike the colours'); v.struck=True; w.run(60)
    print('##',before,'then',after,'off',round(bearing_and_distance(w.position,v.position)[1]/1852,2)); setsea(w,before); t=w.clock.tick
    for x in('take possession of her','take possession of the Marie','board the prize with Mr Pascoe and ten hands'): q(w,x,n=260)
    w.run(60); setsea(w,after); w.run(2400); show(w,t,None,260); q(w,'the boat','the prizes'); print('   lost/dead',[p.name for p in w.registry.persons() if p.dead])
go('very heavy','very heavy'); go('moderate','very heavy')
