"""690. Ships who have NOT foundered: every log's hash and last lines, to lay beside the other tree. alive.py K DIR aground|hoveto|struck|bilged"""
import sys,hashlib,collections; from datetime import datetime; A=sys.argv[:]; C=A[3]; sys.path.insert(0,'.')
K_=A[1]; exec(open(K_+'/scene.py').read()); from freesail.api.session import make_world; from freesail.core.world import Scenario; from freesail.world.geo import Position
def world(lat,lon,hd,frm,kn):
    from tests.test_ground import thick_world,FRIGATE  # its scene, by its own maker
    return thick_world(FRIGATE,Position(lat,lon),hd,datetime(1805,6,12,12,0),from_deg=frm,knots=kn)
def end(w,note=''):
    print('END',note,w.clock.tick); 
    for i,x in w.hulls.items(): print('  ',i,x.ship.name,'aground',bool(x.ship.extra.get('aground')),'foundered',x.ship.extra.get('foundered'),'log',len(x.log),hashlib.md5(repr([(e.tick,e.kind,e.text) for e in x.log]).encode()).hexdigest()[:12],dict(collections.Counter(e.kind.split('.')[0] for e in x.log)))
if C in('aground','bilged'):
    w=world(50.01,-4.99,315.0,180.0,22.0 if C=='bilged' else 9.0); say(w,'set plain sail'); say(w,'steer NW'); 
    while w.clock.tick<14400 and not w.ship.extra.get('aground'): w.run(10)
    t=w.clock.tick; print('aground at',t,w.ship.extra.get('aground') and str(w.ship.extra['aground'])[:160]); f0=None
    for k in range(6*12):
        w.run(600 if k else 60); f=w.ship.extra.get('foundered')
        if f and not f0:
            f0=f; print('LOST at',f,'aground still',bool(w.ship.extra.get('aground'))); [say(w,o) for o in ('the ship','who is aboard','where am I','the well','the anchor')]
        if f0 and w.clock.tick>f0+9000: break
    for e in w.log:
        if e.kind.startswith(('ship.','ground','well','clock')) and e.tick>=t and (not f0 or e.tick>=f0-120): print('    ',e.tick,e.severity.name,e.kind,e.text[:180]) if e.kind!='clock.bell' or f0 else None
    say(w,'the ship'); say(w,'come aboard'); say(w,'set the topsails')
    if f0:
        for o in ('go to the launch','give way','steer south'): say(w,o)
        w.run(900); print('  followed',w.followed,'gone',w.first_hull.__dict__.get('gone_from_the_sea')); [say(w,o) for o in ('where am I','come aboard')]; w.run(600); print('  followed',w.followed)
else:
    w,j=scene(alone=True,company=False,nation='france' if C=='struck' else 'britain')
    if C=='hoveto':
        for o in ('weigh anchor','set plain sail'): say(w,o)
        w.run(1800); say(w,'heave to'); w.run(7200); say(w,'the ship'); say(w,'fill and stand on') ; w.run(1200)
    else:
        for o in ('beat to quarters','cast loose the guns'): say(w,o)
        w.run(400); [say(w,o) for o in ('engage the Juno on both sides','fire as they bear')]
        while w.clock.tick<9000 and not w.vessels.get('juno').struck: w.run(30)
        print('struck',w.clock.tick,w.vessels.get('juno').struck); [say(w,o) for o in ('cease firing','take possession of the Juno')]; w.run(3600); [say(w,o) for o in ('the prizes','the ship')]; print(w.follow('Juno').text); w.run(1800); say(w,'the ship')
end(w,C); print('ended well')
