# scenes in which the player goes into other ships; the save, its checkpoint, and where the player was at every second.  scn.py OUT SCENE...
import json,sys,pathlib,pickle
sys.path.insert(0,'/tmp/probes/p23'); import plan
sys.path.insert(0,'.')
from freesail.core import replay
from freesail.world.knowledge import players_person
from tests.test_between_hulls import _brig_alongside
out=pathlib.Path(sys.argv[1]); out.mkdir(exist_ok=True,parents=True)
class G:
    def __init__(s,w): s.w=w; s.at={}; s.him=w.people.captain; s.marks={}
    def see(s): s.at[s.w.clock.tick]=(str(getattr(players_person(s.w),'hull','')),str(s.w.followed))
    def run(s,n):
        for _ in range(n): s.w.run(1); s.see()
    def do(s,t):
        e=s.w.submit(t); s.see(); print('   %5d %-40s %s | %s'%(s.w.clock.tick,t,e.kind,e.text[:110])); return e
    def till(s,f,n=5000):
        k=0
        while not f():
            s.run(1); k+=1
            if k>n: raise SystemExit('never')
    def there(s,hid): s.till(lambda: s.at[s.w.clock.tick]==(hid,hid))
def boat(g,x): g.do(f'send the boat to the X with {g.him.name}'); g.there(x); g.marks['aboard']=g.w.clock.tick; g.run(60)
def home(g): g.do('come aboard'); g.there(str(g.w.first_hull.id)); g.marks['home']=g.w.clock.tick; g.run(60)
def end(g,name):
    w=g.w; p=out/f'{name}.json'; replay.save_to_file(w,p); d=json.loads(p.read_text())
    pickle.dump({'log':{str(k):[(e.tick,e.kind,e.text) for e in h.log.all()] for k,h in w.hulls.items()},'at':g.at,'marks':g.marks,'digest':{str(k):h.log.digest() for k,h in w.hulls.items()},'end':w.clock.tick},open(out/f'{name}.pkl','wb'))
    print('==',name,'end',w.clock.tick,'marks',g.marks,'his_moves',d.get('his_moves'),'player_in',d.get('player_in'),'now',g.at[w.clock.tick])
for name in sys.argv[2:]:
    if name.startswith('prize'):
        from tests.test_prizes import _frigate
        def struck():
            w=_frigate(); w.submit('set plain sail'); w.submit('heave to'); w.world_order('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest'); w.world_order('ship "X": intent bound for Brest'); w.run(61); w.world_order('ship "X": order heave to for a watch'); w.run(120); return w,w.vessels.find('X'),w.vessels.find('X').crew
        w,b,x=struck(); print('  ',w.submit('take possession of her').kind); print('  ',w.world_order('ship "X": order heave to for a watch').text[:90]); w.run(120)
    else: w,b,x=_brig_alongside()
    g=G(w); g.see(); X=str(x.id); print('#',name)
    if name=='visit': boat(g,X); g.do('say she is a fine brig'); home(g); g.do('set the royals'); g.run(30); g.do('say all is well'); g.run(60)
    if name=='stays': boat(g,X); g.do('say she is a fine brig'); g.do('steer west'); g.run(120)
    if name=='twice': boat(g,X); home(g); g.run(900); boat(g,X); g.do('say here again'); g.run(60)
    if name=='lost_after': boat(g,X); g.do('say she is a fine brig'); home(g); g.run(130); g.do('say all is well'); g.run(60)
    if name=='lost_under': boat(g,X); g.do('say she is a fine brig'); g.run(130); g.do('say where are we'); g.run(60)
    if name=='follows': boat(g,X); w.follow('the ship'); g.see(); g.do('set the royals'); g.run(60); w.follow('X'); g.do('say back with her'); g.run(60); home(g); g.do('say all is well'); g.run(30)
    if name=='boat': g.do('go to the launch'); g.run(120); g.do('say in the launch'); g.run(30)
    if name=='prize': boat(g,X); g.do('set the royals'); g.do('steer west'); g.do('say she is ours'); g.run(200)
    if name=='prize_home': boat(g,X); g.do('say she is ours'); home(g); g.do('say home again'); g.run(60)
    if name=='fol_home': w.follow('X'); g.see(); g.run(5); w.follow('the ship'); g.see(); g.do('say one'); g.run(1400); g.do('set the royals'); g.do('say all is well'); g.run(60)
    if name=='watch': g.do('say one'); g.run(300); w.follow('X'); g.see(); g.run(1300); w.follow('the ship'); g.see(); g.run(5); g.do('set the royals'); g.do('say all is well'); g.run(60)
    if name=='never': g.do('say one'); g.run(1500); g.do('say all is well'); g.run(60)
    end(g,name)
