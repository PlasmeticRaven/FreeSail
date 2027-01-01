import sys,os,json,math; S='SCRATCH'; t,mode,src=sys.argv[1:4]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import freesail.api.sail_keys as K
class _S: token_hex=staticmethod(lambda n:'ab'*n)
K.secrets=_S
from datetime import datetime
from tests.test_ports import at_anchor_in,events,world_at
from freesail.core import replay; from freesail.api.session import ship_factory
def q_(w): return [(i.evo.id,i.params.get('course_deg'),i.waiting) for i in w.ship.extra['evolutions'].instances if i.evo.id in('tack','wear')]+[w.ship.extra.get('course_pending')]
G={'waiting':('a',['steer SE by S','steer SW','steer SE by S'],45),'named':('a',['steer SE by S','wear ship'],45),'round':('s',['steer SE by S','steer W by N'],60)}
for g,(sc,seq,gap) in G.items():
    p=f'{S}/out37/sv-{src}-{g}.json'
    if mode=='PLAY':
        if sc=='a':
            w=at_anchor_in({"lat_deg":50.1631,"lon_deg":-5.0345},heading=0.0,wind=0.0,start=datetime(1805,6,14,10,0)); w.submit('get under way')
            while w.at_anchor: w.run(10)
            w.run(60)
        else:
            w=world_at({"lat_deg":49.6,"lon_deg":-5.4},heading=270.0,wind=0.0,speed=4.0); w.submit('set plain sail'); w.run(900)
        for o in seq: w.submit(o); w.run(gap)
        replay.save_to_file(w,p); a=q_(w); d0=w.log.digest()[:12]; w.run(900); json.dump([a,d0,w.log.digest()[:12]],open(p+'.said','w')); print(t,g,'saved with',a,'| then',w.log.digest()[:12],round(math.degrees(w.ship.dyn.heading)%360))
    else:
        a,d0,d1=json.load(open(p+'.said')); d=json.load(open(p)); d['build']={'name':'another','rules':'x'}; d['builds']=[d['build']]; json.dump(d,open(p.replace('.json','-acts.json'),'w'))
        for f in (p,p.replace('.json','-acts.json')):
            w,r=replay.load_report(f,ship_factory); s0=w.log.digest()[:12]==d0; b=q_(w); w.run(900); print(t,'reads',src,g,r.how,'log same',s0,'queue same',json.dumps(a,default=list)==json.dumps(b,default=list),'| a quarter on',w.log.digest()[:12],'as never saved',w.log.digest()[:12]==d1,'head',round(math.degrees(w.ship.dyn.heading)%360),[x[:200] for x in r.words[1:]])
