import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.environ['S']+'/p151')
import re
import kbs
from kbs import two_frigates,letters,T,K,TH,D
from freesail.world.water import WaterState
_real=None
def two_frigates():
    # the builder's scene; where the trunk refuses her captain `take the letter` (269) it is put in his keeping by hand, and said
    try: return kbs.two_frigates()
    except AssertionError as e:
        print('   (scene: refused on this tree:',e.args[0],'; the letter put in her captain\'s keeping by hand)')
        import gc
        w=e.__traceback__.tb_next.tb_frame.f_locals['w']; hull=e.__traceback__.tb_next.tb_frame.f_locals['hull']; vessel=e.__traceback__.tb_next.tb_frame.f_locals['vessel']
        t=[t for t in TH.things_of(w) if t.is_letter and not t.keeper][0]; t.keeper='captain'; t.keeper_home=str(hull.id); t.place=t.spot=''; t.hull=None
        with w.as_hull(hull): w.submit('come on deck'); w.run(5)
        return w,vessel,hull
def end(w,vessel,hull,how):
    if how=='founders':
        with w.as_hull(hull): hull.water._founder(WaterState(),w.clock.tick)
        w.run(70)
    else: print('   put_out ->',vessel.put_out()); w.run(130)
    print('   her hull gone from the world:',str(hull.id) not in w.hulls)
def ask(w,hull,*orders):
    who=hull.ship.name
    for o in orders:
        with w.as_hull(hull): r=w.submit(o)
        print(f'   [{who}] {o} -> {r.text[:420]}')
def wo(w,t): r=w.world_order(t,'the director'); print(f'   [director] {t} -> {r.text[:330]}'); return r
def goes(w,ship,who,to): 
    return wo(w,f'ship "{ship}": order send the boat to {to} with {who}')
def wait(w,f,n=200):
    for _ in range(n):
        if f(): return True
        w.run(30)
    return False
def urgent(w,since,pat='.'):
    for e in w.players.log:
        if e.tick>=since and e.severity.name in('NOTABLE','URGENT') and re.search(pat,e.text): print('   log:',e.text[:260])
