# the captain sent out of the ship (put aboard another, or landed), or below; then sixty shots across her after deck: who of the quarterdeck is hurt?
import sys,os; sys.path.insert(0,os.getcwd())
from collections import Counter
from tests.test_between_hulls import _brig_alongside
from freesail.combat import hits as H
from freesail.world import movement as M
for case in('aboard, on deck','gone below','away in another ship'):
    w,b,x=_brig_alongside(); w.submit('beat to quarters'); w.run(180); cap=w.people.captain; ship=w.ship
    if case=='gone below': print(w.submit('go below').text[:80])
    if case.startswith('away'): M.put_aboard(w,cap,x); w.follow('the ship')
    L=[]; r=H.hit_man
    H.hit_man=lambda s,m,k,*a,**q: L.append(m)   # counted, nobody struck down
    rng=w.rng.stream('probe'); Len=float(ship.hull.length); from freesail.combat.hits import _damage
    for i in range(400): H._casualties(ship,_damage(ship),1.0,-0.4*Len,'deck',rng,w.clock.tick)
    H.hit_man=r
    print(os.path.basename(os.getcwd()),case,'| captain is',getattr(cap,'hull',None),cap.where,'| hurt',len(L),'the captain',sum(m.id==cap.sailor_id for m in L),Counter(m.post or 'hand' for m in L).most_common(4))
