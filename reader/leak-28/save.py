# one game on the tree this is run from: orders, a world order refused and one done, a save with its checkpoint, read back both ways, run on. save28.py GAME OUTDIR
import sys,os,json,hashlib,shutil; sys.path.insert(0,os.getcwd())
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
import freesail.api.sail_keys as K, freesail.core.world as CW
class _S: token_hex=staticmethod(lambda n:'ab'*n)
K.secrets=_S; CW.rules_fingerprint=lambda *a:'the same'  # the door's salt is by chance and the build's mark by its files: neither is the game's
g,out=sys.argv[1],Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
H=lambda b:hashlib.sha256(b if isinstance(b,bytes) else json.dumps(b,sort_keys=True,default=str).encode()).hexdigest()[:16]
P=lambda b:b.replace(b'scratchpad/l1',b'scratchpad/l0')  # the two checkouts' own folders
def st(w): # every hull's log, the save's words, the pickled state
    return dict(tick=w.clock.tick,log=w.log.digest()[:16],hulls=H({str(k):h.log.digest() for k,h in w.hulls.items()}),n=len(w.hulls),ves=len(list(w.vessels.all())) if hasattr(w.vessels,'all') else None,save=replay.save_digest(w.save())[:16],state=H(P(replay.checkpoint_bytes(w))))
def say(k,*v): print(g,'|',k,'|',*v,flush=True)
def go(w,s): w.run(s)
F=Path('tests/fixtures/saves')
if (F/(g+'.checkpoint')).exists():
    h,w=replay.read_checkpoint(F/(g+'.checkpoint')); say('header',H({k:v for k,v in h.items()})); say('read',st(w))
    if (F/(g+'.json')).exists():
        w,r=replay.load_report(F/(g+'.json'),ship_factory); say('load',r.how,r.checkpoint,H(r.words)); say('loaded',st(w))
    can=False
elif g=='boat-between':
    from tests.test_between_hulls import _brig_alongside
    w,_v,_x=_brig_alongside(); can=True; e=w.submit('send the boat to the X with the master'); say('order',e.kind,e.text[:160]); go(w,240); say('away',w.dealings.boat.away)
else:
    sf=load_scenario(f'data/scenarios/{g}.yaml'); w=make_scenario_world(sf); begin(w,sf); go(w,300); can=True
    for o in sys.argv[3:]: e=w.submit(o); say('order',o,e.kind,e.text[:160])
    go(w,600); 
say('boat',[(e.tick,e.text[:110]) for e in w.log if 'boat' in e.text.lower()][-4:])
before=st(w)
for o in ('ship "Nobody At All": intent bound for Falmouth','person: make "Mr Kitto", a passenger, on the quarterdeck','what nonsense is this','aboard: a sealed packet, in the hold, from the Custom House'):
    e=w.world_order(o,'the reader'); say('world order',e.data.get('result'),e.text[:150]); say('after it',st(w))
go(w,120); p=out/'a.json'; replay.save_to_file(w,p); say('at the save',st(w))
raw=__import__('gzip').open(replay.checkpoint_path(p)).read(); say('checkpoint file',len(raw),H(P(raw[raw.index(b"\n"):]))); say('save file',H(p.read_bytes()))
a,r=replay.load_report(p,ship_factory); say('by checkpoint',r.how,r.checkpoint); say('it is',st(a))
h,(b)=replay.read_checkpoint(replay.checkpoint_path(p))
u=replay._Unpickler(__import__('io').BytesIO(replay.checkpoint_bytes(w))); game,ship=u.game(); say('game()',type(game).__name__,ship,len(u._kept),game.log.digest()[:16])
if can:
    c,r=replay.load_report(p,ship_factory,replay_anyway=False) if 0 else (replay.replay(json.loads(p.read_text()),ship_factory),None); say('by its acts',st(c))
go(w,600); go(a,600); say('live on',st(w)); say('checkpoint on',st(a)); 
if can: go(c,600); say('acts on',st(c))
say('same on',w.log.digest()==a.log.digest(), (not can) or c.log.digest()==w.log.digest())
q=out/'b.json'; replay.save_to_file(a,q); z,r=replay.load_report(q,ship_factory); say('again',r.how,st(z))
