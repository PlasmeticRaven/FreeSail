# sv34.py PLAY TREEOUT | READ SRC : whole Falmouth games with the pilot, saved with him at work, read by the checkpoint and by the acts
import sys,os,json,hashlib,re; S='SCRATCH'; O=S+'/out34/'; sys.path.insert(0,os.getcwd())
import freesail.api.sail_keys as K, freesail.core.world as CW
class _S: token_hex=staticmethod(lambda n:'ab'*n)
K.secrets=_S; me=os.path.basename(os.getcwd())
from freesail.core import replay
CW.rules_fingerprint=lambda *a:'x'
if hasattr(replay,'rules_fingerprint'): replay.rules_fingerprint=CW.rules_fingerprint
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
from freesail.api.session import ship_factory
def st(w):
    b=replay.checkpoint_bytes(w)
    return [w.clock.tick,{str(k):h.log.digest()[:12] for k,h in w.hulls.items()},hashlib.sha256(re.sub(rb'scratchpad/p\w',b'scratchpad/pX',b)).hexdigest()[:12]]
def go(w,t):
    for l in t.strip().split('\n'):
        w.run(int(l[5:])) if l.startswith('tick ') else w.submit(l)
IN="tick 1800\nsteer north\ntick 4200\nhail the pilot\ntick 900\ntake the pilot\ntick 900\nlet the pilot take her in\ntick 1200"
REST="tick 3300\ncome to an anchor\ntick 900"
def state(w):
    d=w.dealings; return dict(conn=d.conn,i=d.conn_i,inward=d.conn_inward,wait=bool(d.conn_wait),anch=bool(w.at_anchor),agr=any(e.kind=='ship.aground' for e in w.log),words=[e.text[:140] for e in w.log if e.kind.startswith('port.pilot')][-1:])
mode=sys.argv[1]
if mode=='PLAY':
    for g,after in (('a','tick 60'),('late','tick 14400'),('under','set the topsails\ntick 300\nweigh anchor\ntick 900')):
        sf=load_scenario('data/scenarios/lesson-falmouth.yaml'); w=make_scenario_world(sf); begin(w,sf)
        def sv(tag):
            p=f'{O}sv-{me}-{g}-{tag}.json'; replay.save_to_file(w,p); a=st(w); s=state(w); return p,a,s
        keep=[]
        go(w,IN)
        if g=='a': keep.append(sv('in'))
        go(w,REST); go(w,after); w.submit('let the pilot take her out')
        for tag,t in (('o10',600),('o35',1500),('o60',1500)):
            w.run(t); keep.append(sv(tag))
            if g!='a' and tag=='o60': pass
        w.run(600); end=st(w)
        for p,a,s in keep: json.dump([a,s,end[0],end],open(p+'.said','w')); print(me,os.path.basename(p),a[0],s,flush=True)
else:
    import glob
    for q in sorted(glob.glob(f'{O}sv-{sys.argv[2]}-*.json')):
        a,s,tend,end=json.load(open(q+'.said'))
        w,r=replay.load_report(q,ship_factory); x=st(w); w.run(tend-w.clock.tick); y=st(w)
        print(me,'reads',os.path.basename(q),r.how,'logs same',x[1]==a[1],'| to the end, logs as never saved',y[1]==end[1],'bytes of state at end',y[2]==end[2],state(w),'| aground' if state(w)['agr'] else '')
        d=json.load(open(q)); d['build']={'name':'another','rules':'z'}; d['builds']=[d['build']]; z=O+f'z-{me}-{os.path.basename(q)}'; json.dump(d,open(z,'w'))
        w,r=replay.load_report(z,ship_factory); x=st(w); print('   acts',r.how,x[1]==a[1],state(w),'\n      '.join(t[:300] for t in r.words),flush=True)
