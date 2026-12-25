import sys,os,math
sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from tests.test_knowledge import OFF_THE_LIZARD
def world(sails,off=68.0,wind=45.0,speed=0.0,ship='xebec'):
    w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,10,10,0),wind_from_deg=270.0,wind_speed_kn=wind,gustiness=0.0,variability=0.0,ship_heading_deg=(270+off)%360,ship_speed_kn=speed,position={'lat_deg':47.0,'lon_deg':-8.0}))
    return w
def off(w): return math.degrees(abs(units.relative_bearing(w.ship.dyn.heading,w.wind.direction_from)))
def st(w): return f"off {off(w):.0f} way {units.ms_to_knots(w.ship.dyn.u):.1f} heel {math.degrees(w.ship.dyn.heel):.0f} set {[s for s,x in w.ship.sails.items() if x.is_set]}"
def o(w,x):
    n=len(w.log.all()); e=w.submit(x); print(f"  t={w.clock.tick} > {x}\n      {e.kind}: {' '.join(e.text.split())[:420]}"); return e
def run(w,s,show=True):
    n=len(w.log.all()); w.run(s)
    if show:
        for e in w.log.all()[n:]:
            if any(k in e.kind for k in('evolution','sail','order','ship','gear','deck','helm')): print(f"      [{e.tick}] {e.kind}: {e.text[:170]}")
    print('    ',w.clock.tick,st(w))
if __name__=='__main__':
    w=world([]); print(list(w.ship.sails)); print(st(w))
    for x in('set the foresail','set the mizen'): o(w,x)
    run(w,400); print(st(w)); o(w,'tack ship')
