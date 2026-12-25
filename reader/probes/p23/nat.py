# a boat refused in play (a mile and more), taken in a replay that has the brig nearer: where is the player handed over, and whose are the orders?  nat.py OUT
import json,sys,pathlib
sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.knowledge import players_person
from tests.test_crews import hove_to_world
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True,parents=True)
def where(w): return (str(getattr(players_person(w),'hull','')),str(w.followed))
AT='ship: a merchant brig "X" of Britain at 49 30 N 5 %s W, bound for Falmouth'
w=hove_to_world(); w.world_order(AT%'28.2'); w.world_order('ship "X": intent bound for Falmouth'); w.run(61); w.world_order('ship "X": order heave to for a watch'); him=w.people.captain
def do(t): e=w.submit(t); print('  play %5d %-45s %s | %s'%(w.clock.tick,t,e.kind,e.text[:130]))
do(f'send the boat to the X with {him.name}'); w.run(1400)
for t in ('set the royals','say all is well at home','take in the royals','make sail'): do(t); w.run(60)
s=json.loads(json.dumps(w.save())); print('play ends',w.clock.tick,where(w),'his_moves',s.get('his_moves'),'player_in',s.get('player_in'))
for e in s['inputs']:
    if 'world_order' in e and '28.2' in str(e): e.update(json.loads(json.dumps(e).replace('28.2','29')))
b={'name':'another','rules':'0000aaaa1111bbbb'}; s|={'build':b,'builds':[b]}; p=D/'nat.json'; p.write_text(json.dumps(s))
for to in (None,1500):
    g,rep=replay.load_report(p,ship_factory,until_tick=to); print('## loaded to',to,'at',g.clock.tick,'player',where(g))
    for x in rep.words: print('     ',x[:600])
    for hu in g.hulls.values(): print('     ',hu.ship.name,[(e.tick,e.kind,e.text[:110]) for e in hu.log.all() if e.tick>=1400 and (e.kind=='agent.spoke' or e.kind.startswith('order'))])
