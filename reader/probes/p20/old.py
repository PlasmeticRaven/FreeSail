# a save the TRUNK makes with the player gone into another ship and home: loaded on the trunk's own build and on the stage; and with the ship lost in the replay.  old.py make|load OUT
import json,sys,pathlib
sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.knowledge import players_person
from freesail.core.world import World
from tests.test_between_hulls import _brig_alongside
D=pathlib.Path(sys.argv[2]); D.mkdir(exist_ok=True,parents=True); p=D/'old.json'
def where(w): return (str(getattr(players_person(w),'hull','')),str(w.followed))
if sys.argv[1]=='make':
    w,b,x=_brig_alongside(); him=w.people.captain; X=str(x.id); T={}
    def do(t): e=w.submit(t); print('%5d %-45s %s | %s'%(w.clock.tick,t,where(w)[1],e.text[:120]))
    def there(h):
        while where(w)!=(h,h): w.run(1); assert w.clock.tick<9000
    do(f'send the boat to the X with {him.name}'); there(X); T['aboard']=w.clock.tick; w.run(60)
    do('say she is a fine brig'); do('come aboard'); T['called']=w.clock.tick; w.run(120); do('say waiting aboard her for the boat'); w.run(300); do('write a letter to her master: "My thanks for the claret."'); w.run(200); do('say farewell to her people')
    there(str(w.first_hull.id)); T['home']=w.clock.tick; w.run(60)
    for t in ('set the royals','say all is well at home','take in the royals'): do(t); w.run(30)
    replay.save_to_file(w,p,checkpoint=False); (D/'T.json').write_text(json.dumps(T|{'end':w.clock.tick,'log':w.first_hull.log.digest(),'where':where(w)})); print(T,'end',w.clock.tick,where(w),'keys',[k for k in ('his_moves','player_in') if k in w.save()])
else:
    T=json.loads((D/'T.json').read_text()); d=json.loads(p.read_text()); print('his_moves' in d,'player_in' in d,replay.stamp_of(d))
    def show(tag,at_lost,to=None):
        whole=World._second
        def sinks(self):
            whole(self)
            if at_lost and self.is_followed and self.clock.tick==at_lost and (v:=self.vessels.find('X')): v.done=True
        World._second=sinks
        try:
            w,rep=replay.load_report(p,ship_factory,until_tick=to); print('##',tag,'road',rep.road,'at',w.clock.tick,where(w),'log as in play',w.first_hull.log.digest()==T['log']); [print('     ',x[:700]) for x in rep.words]
            for hu in w.hulls.values(): print('     ',hu.ship.name,'has',[ (e.tick,e.text[:75]) for e in hu.log.all() if e.tick>T['aboard'] and (e.kind in ('agent.spoke','free.line') or 'royals' in e.text)])
        except replay.ReplayRefused as e: print('##',tag,'REFUSED'); [print('     ',x[:700]) for x in e.report.words]
        finally: World._second=whole
    show('runs true',0); show('runs true, to while aboard',0,T['aboard']+30)
    show('lost before he called',T['aboard']+30); show('lost after he called',T['called']+150); show('lost after he called, to 200 s on',T['called']+150,T['called']+350)
