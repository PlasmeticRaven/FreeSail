"""Reads and prints: fault 547's roads by the game's own doors, behind the tests' own stand-in."""
import sys,json,tempfile; from pathlib import Path
sys.path.insert(0,'.'); sys.path.insert(0,'tests')
from test_agent_api import WEIGHTS, Game, _door, _granted, _reply
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import seats
from freesail.world.orders import director_seats
K='own/officer of the watch'
def adm(w): return [e['seat_admitted'] for e in w.inputs if 'seat_admitted' in e]
def used(w):
    s=director_seats(w).get(K); return seats.used_words(w,K,s) if s else 'NO SEAT'
def start(b):
    t=Path(tempfile.mkdtemp()); g=Game(t); _granted(g,WEIGHTS); e=g.world.world_order(f'seat: {WEIGHTS} as officer for {b}'); assert e.data['result']=='done',e.text
    return t,g,_door(g,'officer',WEIGHTS)
def sb(g,k,n,s=600):
    for _ in range(n):
        if g.world.agents['officer of the watch'].agent.released: return
        _reply(g,'officer',k,'',('stand_by',{'until':'ten minutes'})); g.driver.tick(s)
def note(a): 
    b=next(t['content'] for t in a['turns'] if t['role']=='operator'); i=b.find('The director seats you'); return b[i:b.find('.',i)+1] if i>=0 else None
def drop(g,k): 
    r=g.http.post('/api/agents/officer/release',json={'reason':'the door closed','key':k}); assert r.status_code==200
def out(g,k,label):
    n=0
    while not g.world.agents['officer of the watch'].agent.released and n<30: sb(g,k,1); n+=1
    a=g.world.agents['officer of the watch'].agent
    print(f'   {label}: stood down after {n} more; samples in all {a.samples}; seat {used(g.world)}; made {g.world.director_seats_made}')
    print('   ',[e.text for e in g.world.log if 'budget of' in e.text][-1:])
print('== A within the minute, 10 samples')
t,g,a=start('10 samples'); print('  first window:',a['words']); print('  first note  :',note(a)); sb(g,a['key'],3); print('  before',used(g.world)); drop(g,a['key']); b=_door(g,'officer',WEIGHTS)
print('  again window:',b['words']); print('  again note  :',note(b)); print('  after',used(g.world),adm(g.world)); out(g,b['key'],'A')
print('== B hours'); t,g,a=start('2 hours'); sb(g,a['key'],1,3000); print('  before',used(g.world)); drop(g,a['key']); b=_door(g,'officer',WEIGHTS); print('  after',used(g.world),adm(g.world),b['words'][-90:]); out(g,b['key'],'B'); print('   at',g.world.clock.tick)
print('== C save'); t,g,a=start('10 samples'); sb(g,a['key'],3); p=t/'k.json'; replay.save_to_file(g.world,p)
for road in ('checkpoint','replay'):
    if road=='replay':
        c=p.with_suffix('.checkpoint'); c.exists() and c.unlink()
    back,rep=replay.load_report(p,ship_factory); g2=Game(t,world=back); g2.world.consent_records_dir=g.records
    print(' ',road,'read',used(back)); b=_door(g2,'officer',WEIGHTS); print('   window:',b['words'][-130:]); print('   note:',note(b)); print('   after',used(g2.world),adm(g2.world)); out(g2,b['key'],'C')
print('== D three drops'); t,g,a=start('10 samples'); k=a['key']
for i in range(4): sb(g,k,2); 
print('  at',used(g.world))
for i in range(4):
    if K not in director_seats(g.world): break
    drop(g,k); b=_door(g,'officer',WEIGHTS); k=b['key']; print('  drop',i,used(g.world))
g.driver.tick(60); print('  a minute on',used(g.world),'samples',g.world.agents['officer of the watch'].agent.samples)
print('== E second seat, station counted before'); t,g,a=start('3 samples'); out(g,a['key'],'E1'); e=g.world.world_order(f'seat: {WEIGHTS} as officer for 5 samples'); print('  ',e.data['result']); a=_door(g,'officer',WEIGHTS); print('  ',a['words'][-90:],used(g.world),adm(g.world)); sb(g,a['key'],2); print('  before',used(g.world)); p=t/'e.json'; replay.save_to_file(g.world,p); back,_=replay.load_report(p,ship_factory); g2=Game(t,world=back); g2.world.consent_records_dir=g.records; b=_door(g2,'officer',WEIGHTS); print('  after',used(g2.world),adm(g2.world)); out(g2,b['key'],'E2')
