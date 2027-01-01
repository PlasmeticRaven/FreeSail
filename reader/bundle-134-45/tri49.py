import sys,os,json; S='SCRATCH'; t,n=sys.argv[1:3]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import tests.test_captain_trials as T
P=[]; 
from freesail.core.world import World
w=T.trial(n); json.dump(dict(digest=w.log.digest()[:16],log=[[e.tick,e.kind,str(e.actor),e.text] for e in w.log]),open(f'{S}/out49/{t}-{n}.json','w')); print(t,n,w.log.digest()[:16],len(w.log),T.states(w))
