import sys,os,collections; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.getcwd()+'/tests')
from tests.test_signal_guns import _company_by_night
from freesail.world import signals as S; from freesail.combat import guns as G; from freesail.api import queries
def log(w,t,who='us',pat=('signal','gun','fired','night','quarters')):
    for e in w.log:
        if e.tick>=t and (e.kind.startswith(('signal','guns','gun','crew.q','quarters','battery')) or 'signal' in e.text): print(f'      {who} [+{e.tick-t}] {e.kind}: {e.text[:210]}')
def state(w,t=''): print('   ',t,collections.Counter((g.side[:4],'loose' if g.cast_loose else 'secured',g.loaded.value if g.loaded else 'empty','out' if g.run_out else 'in') for g in w.ship.guns.values()))
def q(w,*o):
    for x in o: e=w.submit(x); print(f'   > {x} -> [{e.kind}] {e.text[:260]}')
def begin(miles=.6,loose=False,loaded=None,**k):
    w,c=_company_by_night(miles,lantern=True,**k)
    for g in w.ship.guns.values(): g.cast_loose,g.loaded=loose,loaded
    return w,c
def both(w,c,t): log(w,t); log(c.crew,t,'Harpy') if c.crew else None
m=sys.argv[1]; O='make the signal to alter the course to starboard'; R=G.Charge.ROUND
if m=='plain':
    for l in (None,R):
        w,c=begin(loaded=l); t=w.clock.tick; print('## loaded',l); q(w,O); w.run(700); both(w,c,t); state(w)
if m=='loose':
    w,c=begin(loose=True,loaded=R); t=w.clock.tick; print('## cast loose, all loaded'); q(w,O); w.run(700); both(w,c,t); state(w)
if m=='half':  # engaged on one side, the other secured and loaded
    w,c=begin(loaded=R)
    for g in w.ship.guns.values(): g.cast_loose=(g.side=='starboard')
    t=w.clock.tick; print('## the starboard side cast loose and loaded, the larboard secured and loaded'); q(w,O); w.run(700); both(w,c,t); state(w)
if m=='fight': # as a player comes to it: quarters, loaded, fires, secured, an enemy in sight, and the signal
    w,c=begin(); t=w.clock.tick; q(w,'beat to quarters','cast loose the guns','load with round shot'); w.run(900); state(w,'at quarters'); t=w.clock.tick; q(w,O); w.run(500); both(w,c,t); q(w,'secure the guns'); w.run(300); state(w,'secured'); t=w.clock.tick; q(w,'make the signal to tack',O); w.run(60); state(w,'a minute on'); q(w,'beat to quarters','cast loose the guns'); w.run(700); both(w,c,t); state(w,'after')
if m=='twice':
    w,c=begin(); t=w.clock.tick; q(w,O); w.run(300); q(w,'make the signal to tack'); w.run(300); q(w,O); w.run(400); both(w,c,t); print('   quarter: haul down at a minute'); w,c=begin(loaded=R); t=w.clock.tick; q(w,O); w.run(60); q(w,'haul down the signal'); w.run(500); both(w,c,t); state(w)
if m=='mid':
    w,c=begin(); t=w.clock.tick; q(w,O); w.run(30); q(w,'cast loose the guns','load with round shot'); w.run(700); both(w,c,t); state(w)
if m=='few':
    for n in (0,1,3):
        w,c=begin(); k=0
        for g in w.ship.guns.values(): k+=1; g.dismounted=k>n
        t=w.clock.tick; print('##',n,'guns fit'); q(w,O); w.run(500); both(w,c,t)
if m=='far':
    for mi in (1.5,3.0,6.0):
        w,c=begin(mi); t=w.clock.tick; print('## miles',mi); q(w,O); w.run(500); both(w,c,t)
if m=='lights':
    w,c=begin(); t=w.clock.tick; q(w,'make the signal to tack','make the signal to anchor','make the signal to wear','make the signal to lie to','make the signal to make sail'); w.run(900); both(w,c,t)
if m=='consort':
    w,c=begin(); h=c.crew; t=w.clock.tick; h.submit('hoist the stern lantern'); 
    with w.as_hull(h): print(h.submit(O).text)
    w.run(500); both(w,c,t); print(collections.Counter((g.cast_loose,g.loaded) for g in h.ship.guns.values()))
if m=='view':
    w,c=begin(); t=w.clock.tick; q(w,O); 
    for k in range(400):
        w.run(1); s=queries.snapshot(w); f=[g for g in s['guns'] if g.get('fired_tick')==w.clock.tick or g.get('last')==w.clock.tick]; r=s.get('rounds')
        if r and r!=globals().get('prev'): print('  +',w.clock.tick-t,'rounds',str(r)[:260],'| out',[g['id'] for g in s['guns'] if g['state']=='run out']); prev=r
if m=='save':
    from freesail.core import replay as P; from freesail.api.session import ship_factory; from pathlib import Path
    from tests.test_known_truths import CUTTER,_sea_at; from datetime import datetime
    w=_sea_at(49.5,-5.5,CUTTER,datetime(1805,6,12,23,0),climatology=True,sky={"weather":"clear","visibility":"the horizon"},crewed={"cap":1}); w.world_order('ship: a brig-sloop "Harpy" of Britain at 49 30.0 N 5 29.1 W, bound for Falmouth, intent: bound for Falmouth','t'); w.run(60); w.submit('heave to'); w.submit('hoist the stern lantern'); w.run(60); t=w.clock.tick; q(w,O); w.run(70); f=Path(os.environ['S'])/'sg/s.json'; P.save_to_file(w,f)
    def on(g,x): g.run(600); print('  ',x,[(e.tick-t,e.kind) for e in g.log if e.tick>=t and 'signal' in e.kind],g.log.digest()[:10])
    on(w,'on')
    for how in('checkpoint','replay','until'):
        if how=='replay': P.checkpoint_path(f).unlink()
        g,r=P.load_report(f,ship_factory,**({'until_tick':t+40} if how=='until' else {})); print('##',how,r.how,' / '.join(r.words)[:150]); on(g,how)
