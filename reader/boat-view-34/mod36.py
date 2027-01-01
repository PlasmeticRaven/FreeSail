# mod36.py TREE : what a model commanding in his boat is given: the words and the pictures, ashore of a headland, and a save made in the boat
import sys,os,json,hashlib; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path[:0]=[os.getcwd(),os.getcwd()+'/tests']
from freesail.ui.painter import Painter,ORBIT
from freesail.agents import tools,pictures as P
from freesail.world import knowledge,stands
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.core import replay; from freesail.api.session import ship_factory
from freesail.api import queries
sf=load_scenario('data/scenarios/lesson-falmouth.yaml'); w=make_scenario_world(sf); begin(w,sf); w.run(600); w.submit('heave to'); w.run(240)
p=Painter(gl=True,wait_s=60.0,orbit=ORBIT); p.gl_wait_s=90.0; P.set_painter(w,p); print('orbit',p.orbit)
O=f'{S}/out36/{t}'; os.makedirs(O,exist_ok=True)
def say(tag,**k):
    r=tools.ship_view(w,'captain',**k)
    if isinstance(r,dict):
        pic=r.get('picture'); print(tag,k,'|',r['words'][:420],'| readings',list(r.get('readings',{}).items())[:4])
        for q in list(p._kept.values())[-1:] if pic else []: open(f'{O}/model-{tag}.png','wb').write(q.data)
    else: print(tag,k,'|',str(r)[:400])
def where(w=w):
    s=tools._senses_of(w,'captain'); print('   where',s.where() if callable(getattr(s,'where',None)) else '', [getattr(s,a) for a in('tokens','spot','place','boat') if hasattr(s,a)]); 
where(); say('deck')
w.submit('go to the launch'); w.run(30); w.submit('out oars'); w.submit('give way'); w.run(60); where()
say('boat',facing='0'); w.submit('step the mast'); w.run(90); w.submit('set the lug'); w.run(300); say('boat-lug'); say('boat-orbit',orbit='yes'); say('boat-astern',facing='180'); say('boat-ship',focused_on='the frigate')
q=f'{S}/out36/boat-{t}.json'; replay.save_to_file(w,q); A=queries.snapshot(w); sd=json.dumps({k:A.get(k) for k in('oars','stand','ships','knowledge','sails')},sort_keys=True,default=str)
for how in('checkpoint','acts'):
    if how=='acts':
        d=json.load(open(q)); d['build']={'name':'another','rules':'x'}; d['builds']=[d['build']]; q2=q.replace('.json','-acts.json'); json.dump(d,open(q2,'w'))
    x,r=replay.load_report(q if how=='checkpoint' else q2,ship_factory); B=queries.snapshot(x); print('save',r.how,[z[:160] for z in r.words[1:]],'| in',x.own.ship.name,'| served the same',sd==json.dumps({k:B.get(k) for k in('oars','stand','ships','knowledge','sails')},sort_keys=True,default=str),B.get('stand'),(B.get('oars') or {}).get('number'),[s['at'] for s in B['ships']],[s['at'] for s in A['ships']])
p.close()
