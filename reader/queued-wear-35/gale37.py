import sys,os,json; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from tests.test_captain_trials import trial
w=trial('trial-station-gale'); json.dump([[e.tick,e.kind,str(e.actor),e.text] for e in w.log],open(f'{S}/out37/gale-{t}.json','w')); print(t,len(w.log),w.log.digest()[:16])
