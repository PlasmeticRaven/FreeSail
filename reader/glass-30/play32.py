# PLAY on a tree and READ on another, by the checkpoint and by the acts: play32.py PLAY|READ GAME FROM   (FROM: the tree that wrote it)
import sys,os,json,hashlib,random,re; sys.path.insert(0,os.getcwd()); O='SCRATCH/out31/'
import freesail.api.sail_keys as K, freesail.core.world as CW
class _S: token_hex=staticmethod(lambda n:'ab'*n)
K.secrets=_S; me=os.path.basename(os.getcwd())
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
from freesail.core import replay; from freesail.api.session import ship_factory
mode,g,src=sys.argv[1:4]; p=O+f'p32-{src}-{g}.json'
def asked(w): return [[e.tick,e.kind,str(e.data.get('id') or e.data.get('sail') or ''),e.text[:110]] for h in w.hulls.values() for e in h.log if e.kind in('lookout.glass','lookout.made_out','helm.set','bearing.taken','order.rejected','gunnery.engage') or e.kind.startswith(('hail','guns.','battery'))]
def st(w):
    was=CW.rules_fingerprint; CW.rules_fingerprint=lambda *a:'x'; b=replay.checkpoint_bytes(w); CW.rules_fingerprint=was
    return [w.clock.tick,{str(k):h.log.digest()[:12] for k,h in w.hulls.items()},hashlib.sha256(re.sub(rb'scratchpad/g\d',b'scratchpad/gX',b)).hexdigest()[:12]]
if mode=='PLAY':
    R=random.Random(5)
    if g=='speck':
        from tests.test_crews import hove_to_world
        w=hove_to_world()
        for x in('ship: a frigate "Near" of Britain at 49 30.1 N 5 29.3 W, bound for Falmouth','ship: a frigate "Far" of Britain at 49 31.2 N 5 20 W, bound for Falmouth'): print(w.world_order(x).text[:120])
        w.world_order('ship "Near": order heave to for a watch'); w.run(240); it=w.readings['strangers']['items']; print([(i['id'],i['name'],i['relative'],i['bearing'],i['estimate'],i['known'][:20]) for i in it])
        near=min(it,key=lambda i:i['estimate_m']); r=near['relative']
        for o in(f'the glass on the sail {r}',f'the glass on the ship {r}',f'take a bearing of the sail {r}',f'make out the ship {r}',f'hail the ship {r}: what ship is that?',f'chase the sail {r}'):
            e=w.submit(o); print('  ',o,'|',e.kind,'|',e.text[:110]); w.run(20)
    else:
        sf=load_scenario(f'data/scenarios/{g}.yaml'); w=make_scenario_world(sf); begin(w,sf)
        for k in range(18):
            w.run(300); it=(w.readings.get('strangers') or {}).get('items') or []
            if len(it)<2: continue
            i=R.choice(it); kind=(i.get('known') or 'sail').split(',')[0].removeprefix('a ').removeprefix('an '); r,b,d=i['relative'],i['bearing'],i['estimate']
            t=R.choice([f'the {kind} {r}',f'the sail {r}',f'the {kind} bearing {b}',f'the {kind} {r}, bearing {b}, distant {d}'])
            w.submit(R.choice(['the glass on {}','make out {}','the glass on {}','take a bearing of {}' ,'chase {}' if k>12 else 'the glass on {}']).format(t))
    w.run(300); replay.save_to_file(w,p); a=st(w); x=asked(w); w.run(600); json.dump([a,st(w),x],open(p+'.said','w')); print(me,g,'played',a[:2])
else:
    A,B,X=json.load(open(p+'.said')); w,r=replay.load_report(p,ship_factory); a=st(w); w.run(600); b=st(w)
    print(f'{me} reads {src}\'s {g}: by {r.how}; the state the same to the byte',a==A,'; ten minutes on the same',b==B)
    d=json.load(open(p)); d['build']={'name':'another','rules':'x'}; d['builds']=[d['build']]; q=O+f'o32-{me}-{src}-{g}.json'; json.dump(d,open(q,'w'))
    w,r=replay.load_report(q,ship_factory); y=asked(w); D=[(m,n) for m,n in zip(X,y) if m!=n]
    print('   by the acts: the logs the same',st(w)[1]==A[1],'| lines that name a sail',len(X),len(y),'apart',len(D)); [print('      was',m,'\n      now',n) for m,n in D[:3]]; [print('      SAID:',x[:330]) for x in r.words[1:]]
