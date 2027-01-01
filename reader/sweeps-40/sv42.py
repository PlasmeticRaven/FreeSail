import sys,os,json,math; S='SCRATCH'; t,mode=sys.argv[1:3]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import freesail.api.sail_keys as K
class _S: token_hex=staticmethod(lambda n:'ab'*n)
K.secrets=_S
from datetime import datetime
from tests.test_ports import world_at
from freesail.core import replay; from freesail.api.session import ship_factory
G={'out-pulling':['sweep her',900],'getting-out':['sweep her',60],'laying-in':['sweep her',900,'in sweeps',30],'quarters':['sweep her',600,'beat to quarters',200],'choice-with':['sweep her',900],'choice-without':['sweep her',10]}
for g,seq in G.items():
    p=f'{S}/out42/sv-{g}.json'
    if mode=='PLAY':
        kw=dict(fit='amazon class 1795, with sweeps') if g=='choice-with' else dict(fit='carronades, without sweeps') if g=='choice-without' else {}
        ship='frigate-36' if g=='choice-with' else 'cutter' if g=='choice-without' else 'xebec'
        w=world_at({"lat_deg":49.6,"lon_deg":-5.4},heading=270.0,ship=f'data/ships/{ship}.yaml',wind_kn=0.0,start=datetime(1805,6,14,11,30),**kw)
        for o,s in zip(seq[::2],seq[1::2]): print('  ',w.submit(o).text[:120]); w.run(s)
        replay.save_to_file(w,p); d0=w.log.digest()[:12]; w.run(2400); json.dump([d0,w.log.digest()[:12]],open(p+'.said','w')); print(t,g,'| then',w.log.digest()[:12],round(w.ship.dyn.u*1.944,2))
    else:
        d0,d1=json.load(open(p+'.said')); d=json.load(open(p)); d['build']={'name':'another','rules':'x'}; d['builds']=[d['build']]; json.dump(d,open(p.replace('.json','-acts.json'),'w'))
        for f in (p,p.replace('.json','-acts.json')):
            w,r=replay.load_report(f,ship_factory); s0=w.log.digest()[:12]==d0; w.run(2400); print(t,g,r.how,'log same',s0,'| on, as never saved',w.log.digest()[:12]==d1,round(w.ship.dyn.u*1.944,2),[x[:150] for x in r.words[1:]])
