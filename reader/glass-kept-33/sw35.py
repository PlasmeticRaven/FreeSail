import sys,os,json; S='SCRATCH'; t,mode=sys.argv[1:3]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import freesail.api.sail_keys as K
class _S: token_hex=staticmethod(lambda n:'ab'*n)
K.secrets=_S
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.core import replay; from freesail.api.session import ship_factory
q=S+'/out35/sch-save.json'
if mode=='PLAY':
    sf=load_scenario('data/scenarios/merchant-intent.yaml'); w=make_scenario_world(sf); begin(w,sf); w.run(21600); replay.save_to_file(w,q); w.run(3600); print('never saved',w.log.digest()[:16],len(w.log))
else:
    w,r=replay.load_report(q,ship_factory); print(t,r.how); w.run(3600); print('  an hour on',w.log.digest()[:16],len(w.log))
    d=json.load(open(q)); d['build']={'name':'another','rules':'x'}; d['builds']=[d['build']]; json.dump(d,open(S+'/out35/sch-acts.json','w'))
    w,r=replay.load_report(S+'/out35/sch-acts.json',ship_factory); print('  ',r.how,[x[:420] for x in r.words[1:]])
