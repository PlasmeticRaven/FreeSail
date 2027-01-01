from lib import *
from dataclasses import replace
from freesail.world import knowledge
def setsea(w,state):
    s=w.__dict__['_own'].sea; r=type(s).reading; s.reading=lambda: replace(r(s),state=state,words=f'a {state} sea')
m=sys.argv[1]
if m=='founder':
    from freesail.world.water import water_of,WaterState
    w,h=make([(0,12),(30,20)]); w.run(900); setsea(w,'very heavy'); t=w.clock.tick; q(w,'go to the boat'); wt=water_of(w.ship); wt.pumps_lost_tick=int(w.clock.tick); print('  (the pumps beaten)')
    o=w.people.find('the surgeon').name
    q(w,f'send the boat to the Harpy with {o}'); w.run(60); show(w,t); q(w,'go to the boat','go to the cutter','abandon ship','take to the boats','everyone to the boats'); 
    w.run(60); b=w.own; 
    f=w.__dict__['_own']; f.water._founder(wt if isinstance(wt,WaterState) else WaterState(),w.clock.tick); w.run(900); print('  log of the boat:'); show(b,t); print('  log of the ship:'); show(f,t); q(w,'where am I','the people',n=500); print('   followed',w.own.id,'captain dead',[ (p.name,p.dead,p.where) for p in w.registry.persons() if 'Bowen' in p.name])
    for p in w.registry.persons():
        if p.dead: print('   dead:',p.name,p.where)
if m=='tow':
    w,h=make([(0,12),(30,20)],consort=None); w.run(900); t=w.clock.tick; q(w,'fill away','tow her with the boat to the NE'); w.run(300); setsea(w,'heavy'); w.run(300); show(w,t); setsea(w,'very heavy'); w.run(700); print('  --'); show(w,t+500); q(w,'the boat')
if m=='errand':
    w,h=make([(0,12),(30,20)],off_nm=1.9); w.run(1200); o=w.people.find('the surgeon').name; t=w.clock.tick; print('off',bearing_and_distance(w.position,h.position)[1]/1852); q(w,f'send the boat to the Harpy with {o}'); w.run(300); setsea(w,'very heavy')
    for k in range(70):
        w.run(60); b=w.dealings.boat
        if k%10==0 or not b.away: print('    ',k,b.away,b.words() if b.away else b.lost,o,w.people.find(o).where if w.people.find(o) else None, w.people.find(o).hull if w.people.find(o) else None)
        if not b.away: break
    show(w,t)
if m=='port':
    from tests.test_boat_hull import CARRICK_ROAD
    w,h=make([(0,12),(30,20)],consort=None,at=(50.05,-5.03)); w.run(1200); from freesail.world.ports import IN_PORT_NM; 
    for lat in (49.95,50.0,50.05,50.08,50.1,50.12,50.14,50.16): p=Position(lat,-5.03); print('   ',lat,(w.ports.in_port_at(p).name if w.ports.in_port_at(p) else None),'very heavy' and (setsea(w,'very heavy') or B.cannot_live(w,31,p)))
if m=='flicker':
    w,h=make([(0,12),(30,20)],consort=None); w.run(900); q(w,'go to the boat'); b=w.own; t=w.clock.tick
    for k in range(30): setsea(w,'very heavy' if k%9!=8 else 'heavy'); w.run(60)
    print('alive after 30 min, heavy one minute in nine:',b.id in w.hulls); show(b,t)
if m=='rates':
    for step in (1,7,60,137,600,3600):
        w,h=make([(0,12),(30,20)],consort=None); w.run(900); w.submit('go to the boat'); b=w.own; f=w.__dict__['_own']; t=w.clock.tick; setsea(w,'very heavy'); n=0
        while n<3600: w.run(min(step,3600-n)); n+=step
        print(step,[(e.tick-t,e.kind) for e in f.log if e.tick>=t and e.kind in('boat.sea','boat.lost')])
if m=='save':
    from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
    w,h=make([(0,12),(30,20),(60,30),(120,40),(240,50),(600,50)]); w.run(900)
    w.submit('go to the boat'); b=w.own
    while sea(w)[0]!='very heavy': w.run(60)
    w.run(300); p=Path(os.environ['S'])/'bt/s.json'; R.save_to_file(w,p); print('saved',w.clock.tick,b.__dict__.get('sea_since')); w.run(600); print('played on', [(e.tick,e.kind,e.text[:60]) for e in w.__dict__['_own'].log if e.kind in('boat.sea','boat.lost')])
    for how in('checkpoint','replay'):
        if how=='replay': R.checkpoint_path(p).unlink()
        g,rep=R.load_report(p,ship_factory,replay_anyway=True); g.run(600); print(how,rep.how,rep.words, [(e.tick,e.kind,e.text[:60]) for e in g.__dict__['_own'].log if e.kind in('boat.sea','boat.lost')],g.log.digest()==w.log.digest())
if m=='consortlost':
    w,h=make([(0,12),(30,20)]); w.run(900); t=w.clock.tick
    with w.as_hull(h): print(h.submit('go to the launch').text[:150])
    w.run(60); setsea(w,'very heavy'); w.run(720); print(' ours'); show(w,t); print(' hers'); show(h,t); q(w,'strangers'); print([ (p.name,p.dead) for p in h.people.people if p.dead], h.people.captain.name, h.people.captain.role, h.captain.state if h.captain else None)
