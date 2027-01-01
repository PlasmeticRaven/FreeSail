import sys; M=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/succ.py').read())
from freesail.world.water import water_of
from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
pat=('alongside','lost','adrift','drown','sea than','command','aboard')
def scene(sink,state,off=.3,also=False):
    w,h=make([(0,12),(30,20)],off_nm=off); w.run(900); f=w.__dict__['_own']; setsea(w,'very heavy' if sink and state=='very heavy' else 'moderate' if state!='heavy' else 'heavy'); wt=water_of(w.ship)
    if sink: wt.pumps_lost_tick=w.clock.tick
    n=books(f),books(h); q(w,'go to the boat',n=70); w.run(60); b=w.own; setsea(w,state); t=w.clock.tick
    if sink: f.water._founder(wt,w.clock.tick)
    q(w,'come alongside the Harpy',n=200); w.run(1200); print('## sink',sink,'sea',state,'off',off,'books',n,'->',books(f),books(h),'dead',dead(w),'boat alive',b.id in w.hulls); print(' boat'); show(b,t,pat); print(' ours'); show(f,t,pat); print(' Harpy'); show(h,t,pat)
    hands=[s for s in f.ship.extra['crew'].sailors if str(s.at or '').startswith('boat')]; print('   hands marked away',len(hands)); q(w,'where am I','the boat','who is aboard','the visitors','come aboard','go to the boat',n=260); w.run(1500); q(w,'where am I','the captain'); return w
if M=='a':
    for a in ((True,'very heavy'),(False,'very heavy'),(False,'moderate'),(False,'heavy')): scene(*a)
if M=='home':   # a sea she lives in: does she come home; the director's boat
    w,h=make([(0,12),(30,20)],off_nm=.3); w.run(900); setsea(w,'moderate'); q(w,'go to the boat',n=60); w.run(60); q(w,'come alongside the Harpy'); w.run(600); print(B.the_sea(w),'boat',[k for k in w.hulls]); q(w,'go to the boat','come alongside the Amazon','come alongside'); w.run(900); q(w,'where am I','the boat'); f=w.__dict__['_own']; print(books(f)); show(f,900,('alongside','hoisted','adrift'))
    o=f.people.find('the surgeon').name
    for st in ('moderate','very heavy'):
        setsea(w,st); e=w.world_order(f'person: "{o}" goes aboard the Harpy by the boat','t'); print('director',st,e.data.get('result'),e.text[:300])
        if st=='moderate': w.run(3600)
if M=='late':  # lying alongside the Harpy in a moderate sea when it gets up; then from a distance she cannot make
    w,h=make([(0,12),(30,20)],off_nm=.3); w.run(900); f=w.__dict__['_own']; setsea(w,'moderate'); w.submit('go to the boat'); w.run(60); w.submit('come alongside the Harpy'); w.run(600); t=w.clock.tick; setsea(w,'very heavy'); w.run(900); print('sea gets up as she lies there',books(f)); show(f,t,pat); show(h,t,pat)
    scene(False,'very heavy',.7)
