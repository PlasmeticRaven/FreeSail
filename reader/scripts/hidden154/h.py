import sys,os; sys.path.insert(0,os.getcwd()); M=sys.argv[1]
from freesail.world.geo import Position,destination
from freesail.combat import action; from freesail.combat.guns import battery_of
from freesail.world import prizes as P
from tests.test_far_last_list import _firing_into_an_enemys_prize,put,_at
NM=1852.
def q(w,*o,n=230):
    for x in o: e=w.submit(x); print(f'   > {x} -> [{e.kind}] {e.text[:n]}')
def b(w): x=battery_of(w.ship); return dict(mark=x.target,words=x.target_words,side=x.engaged,mode=str(x.mode).split('.')[-1],rounds=x.rounds_fired,pending=w.ship.extra.get('mark_changed_hands'))
def log(w,t): [print(f'      [{e.tick-t}] {e.kind}: {e.text[:200]}') for e in w.log if e.tick>=t and (e.kind.startswith('action') or 'guns' in e.kind)]
CLEAR=[None]
def fog(w,on=True):
    for sc in {id(x):x for x in (getattr(w,'game_scenario',None),w.scenario)  if x is not None}.values(): sc.sky={'weather':'fog','visibility':'a cable'} if on else {'weather':'fine','visibility':'the horizon'}
    w.run(61)
import tests.test_far_last_list as T; _wa=T.world_at; T.world_at=lambda *a,**k:_wa(*a,**({'climatology':True,'sky':{'weather':'fine','visibility':'the horizon'}}|k))
def sees(w,v):
    look=w.lookout; return look.sees_her(w,v) if hasattr(look,'sees_her') else [s.seen_as for s in look.sightings if s.feature.modern==v.id]
def scene(hide):
    CLEAR[0]=None; w,brig,am=_firing_into_an_enemys_prize()
    if hide=='fog': fog(w); w.run(2); 
    if hide=='head':
        w._position,w._geo_last=Position(49.97,-5.212),(w.ship_x,w.ship_y); brig.position=Position(49.97,-5.19); w.run(2)
    print('## hidden by',hide,'| sees',sees(w,brig),'nm',round(__import__('freesail.world.geo',fromlist=['x']).bearing_and_distance(w.position,brig.position)[1]/NM,2),b(w)); return w,brig,am
def show(w,brig,hide):
    if hide=='fog': fog(w,False)
    if hide=='head': brig.position=destination(w.position,BR[0],.25*NM) if sees_at(w,brig,destination(w.position,BR[0],.25*NM)) else Position(49.955,-5.222)
BR=[0]
import math
if M=='change':
    for hide in ('none','fog','head'):
        for how in ('retaken','taken'):
            w,brig,am=scene(hide); BR[0]=(math.degrees(w.ship.heading)+90)%360; t=w.clock.tick; r=battery_of(w.ship).rounds_fired
            if how=='retaken': P.retake(w,brig,by='the Amethyst coming up',how='retaken',captor=am)
            else: brig.struck=True
            w.run(240); print(how,'| rounds into her after it',battery_of(w.ship).rounds_fired-r,b(w)); r=battery_of(w.ship).rounds_fired; show(w,brig,hide); w.run(3); print('   shown again: sees',sees(w,brig)); w.run(150); print('   after she shows',battery_of(w.ship).rounds_fired-r,b(w)); log(w,t)
if M=='dis':
    for hide in ('none','fog','head'):
        for pend in (0,1):
            w,brig,am=scene(hide); BR[0]=(math.degrees(w.ship.heading)+90)%360; t=w.clock.tick
            if pend: P.retake(w,brig,by='the Amethyst coming up',how='retaken',captor=am); w.run(3)
            print('pending change' if pend else 'no change'); q(w,'disengage from the brig','disengage from the merchant brig','disengage from her','disengage'); print('    ',b(w)); r=battery_of(w.ship).rounds_fired; w.run(120); q(w,'fire as they bear','disengage'); w.run(60); print('   rounds after',battery_of(w.ship).rounds_fired-r); show(w,brig,hide); w.run(100); print('    shown',sees(w,brig),b(w)); q(w,'engage the merchant brig'); log(w,t)
if M=='order': # held fire, unseen change, then told to fire
    for hide in ('fog','head'):
        w,brig,am=scene(hide); q(w,'hold your fire'); P.retake(w,brig,by='the Amethyst coming up',how='retaken',captor=am); w.run(5); r=battery_of(w.ship).rounds_fired; q(w,'fire as they bear','the enemy'); w.run(200); print('   rounds',battery_of(w.ship).rounds_fired-r,b(w))
if M=='open':
    for how in ('retaken','none'):
        w,brig,am=scene('head'); 
        if how=='retaken': P.retake(w,brig,by='the Amethyst coming up',how='retaken',captor=am)
        w.run(90); r=battery_of(w.ship).rounds_fired; t=w.clock.tick; hd=math.degrees(w.ship.heading)
        for b_ in (90,70,110,50,130):
            p=destination(w.position,(hd+b_)%360,.25*NM); brig.position=p
            if sees(w,brig): break
        print(how,'shows at',b_,sees(w,brig)); w.run(150); print('   rounds',battery_of(w.ship).rounds_fired-r,b(w)); log(w,t)
