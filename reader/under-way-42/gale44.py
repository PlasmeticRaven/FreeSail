import sys,os,json; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import tests.test_captain_trials as T
w=T.trial("trial-station-gale"); json.dump(dict(digest=w.log.digest()[:16],log=[[e.tick,e.kind,str(e.actor),e.text] for e in w.log]),open(f'{S}/out44/{t}-gale.json','w')); print(t,w.log.digest()[:16],len(w.log),T.states(w)[:6])
