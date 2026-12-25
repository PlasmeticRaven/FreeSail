# where the save and the replay have the player in two ships.  My own ways: the order that took the player is another in the replay; the boat is slow; and a replay that takes the player where play did not
import json,sys,pathlib
sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.knowledge import players_person
D=pathlib.Path(sys.argv[1]); 
def where(w): return (str(getattr(players_person(w),'hull','')),str(w.followed))
def go(tag,name,change,tos=(None,)):
    d=json.loads((D/f'{name}.json').read_text()); change(d); want=d['player_in']
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        b=d['build'] if r==replay.BY_TRANSCRIPT else {'name':'another','rules':'0000aaaa1111bbbb'}
        q=D/'l'/f'gov_{r}.json'; q.write_text(json.dumps(d|{'build':b,'builds':[b]}))
        for to in tos:
            try: w,rep=replay.load_report(q,ship_factory,until_tick=to)
            except replay.ReplayRefused as e: print('##',tag,r,to,'REFUSED',e.report.words); continue
            print('##',tag,r,'to',to,'at',w.clock.tick,'player',where(w),'the save says',want if to is None else '',flush=True)
            for x in rep.words[1:]: print('     ',x[:520])
            for hu in w.hulls.values(): print('     ',hu.ship.name,[(e.tick,e.text[:70]) for e in hu.log.all() if e.kind=='agent.spoke' or 'royals' in e.text][-4:])
            w.run(5); w.submit('say after it'); s=json.loads(json.dumps(w.save())); q2=D/'l'/'gov2.json'; q2.write_text(json.dumps(s)); g,rp=replay.load_report(q2,ship_factory); print('      next save: player',where(g),'same log',g.first_hull.log.digest()==w.first_hull.log.digest(),[x[:160] for x in rp.words if 'parted' in x or 'You ' in x])
def orders(d): return [e for e in d['inputs'] if 'order' in e]
def no_boat(d): 
    e=next(e for e in orders(d) if e['order'].startswith('send the boat')); e['order']='say no boat today'
def no_home(d):
    e=next(e for e in orders(d) if e['order']=='come aboard'); e['order']='say I stay'
def boat_after_all(d):
    e=next(e for e in orders(d) if e['order']=='say one'); e['order']='send the boat to the X with Captain Bowen'
which=sys.argv[2:]
if 'a' in which: go('the replay has no boat for the visit','visit',no_boat,(None,1500))
if 'b' in which: go('the replay does not bring the player home','visit',no_home)
if 'c' in which: go('the replay takes the player to the X, where play did not','never',boat_after_all)
if 'w' in which: go('watched the X by choice, and back; the replay takes the player to her','watch',boat_after_all,(None,1500))
if 'e' in which: go('followed by the driver and back, then the replay takes the player','fol_home',boat_after_all)
if 'd' in which: go('stays aboard in play, never goes in the replay','stays',no_boat)
