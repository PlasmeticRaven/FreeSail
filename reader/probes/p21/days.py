# a shipped day as shipped, nobody seated: every ship's log.  days.py SCENARIO HOURS OUT
import sys,json,hashlib,time; sys.path.insert(0,'.')
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
sf=load_scenario(sys.argv[1]); w=make_scenario_world(sf); begin(w,sf); t=time.time(); H=float(sys.argv[2]); gone={}
for _ in range(int(H*60)):
    w.run(60); 
    for k,h in w.hulls.items(): gone[str(k)]=h
out={k:[(e.tick,e.kind,e.text) for e in h.log.all()] for k,h in gone.items()}
print(sys.argv[1].split('/')[-1],'hours',H,'ships',len(out),'lines',sum(map(len,out.values())),'manned',sum(x[1]=='evolution.manned' for v in out.values() for x in v),'waits for hands',sum('ands enough' in x[2] for v in out.values() for x in v),'digest',hashlib.sha256(json.dumps(out,sort_keys=True).encode()).hexdigest()[:16],'%.0f s'%(time.time()-t),flush=True)
