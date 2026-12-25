# IN PLAY: the boat is sent with the player, who watches the X by a driver's follow as it goes; aboard, orders; then the save and its loads.  No replay is made to part.  watchgo.py DIR [home]
import json,sys,pathlib,os; sys.path.insert(0,'.'); sys.path.insert(0,'/tmp/probes/p24')
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.knowledge import players_person
from tests.test_between_hulls import _brig_alongside
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True,parents=True)
def where(w): return (str(getattr(players_person(w),'hull','')),str(w.followed))
w,b,x=_brig_alongside(); him=w.people.captain; X=str(x.id); last=None
def step(n):
    global last
    for _ in range(n):
        w.run(1)
        if where(w)!=last: last=where(w); print('  ',w.clock.tick,'body, followed',last)
print(w.submit(f'send the boat to the X with {him.name}').text[:80]); step(300)
if os.environ.get('WATCH'): w.follow('X'); print('follows the X at',w.clock.tick); step(900); w.submit('say I am aboard her'); step(60)
if len(sys.argv)>2 and sys.argv[2]=='home': print(w.submit('come aboard').text[:80]); step(1100); print(w.submit('set the royals').text[:90]); step(60); w.submit('say all is well at home'); step(30)
replay.save_to_file(w,D/'g.json'); d=json.loads((D/'g.json').read_text()); print('PLAY ends',w.clock.tick,where(w),'his_moves',d.get('his_moves'),'player_in',d.get('player_in'))
os.environ['PLAN']='done=1150'; import plan
L=lambda g:{k:[(e.tick,e.kind,e.text) for e in h.log.all()] for k,h in g.hulls.items()}
for how in ('transcript','acts'):
  for to in [None]:
    if how=='checkpoint': g,rep=replay.load_report(D/'g.json',ship_factory)
    else: bd=d['build'] if how=='transcript' else {'name':'another','rules':'0000aaaa1111bbbb'}; q=D/'q.json'; q.write_text(json.dumps(d|{'build':bd,'builds':[bd]})); g,rep=replay.load_report(q,ship_factory,until_tick=to)
    A,B=L(w),L(g); T=g.clock.tick; print(how,to,where(g),'logs same',all(B[k]==[e for e in A.get(k,[]) if e[0]<=T] for k in B),[(e[0],e[2][:80]) for k in B for e in B[k] if e not in A.get(k,[])][:4],[l[:330] for l in rep.words if 'parted' in l or 'you were' in l])
