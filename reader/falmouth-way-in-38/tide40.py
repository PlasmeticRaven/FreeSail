import sys,io,os; S='SCRATCH'; os.chdir(S+'/c1'); sys.path.insert(0,os.getcwd()); sys.path.insert(0,'tools')
import tests.test_trials_144 as T, json, pathlib, gzip
out=pathlib.Path(S+'/out40/tide')
T.RG.main(['data/regatta/situations/anchor-tideway.yaml','--agent','rules','--out',str(out),'--date','d','--saves',str(out/'saves')],out=io.StringIO())
r=json.loads((out/'d/anchor-tideway/rules.json').read_text()); print({k:r[k] for k in('finished','ended_by','ended_tick','groundings','ran_s') if k in r})
for l in gzip.open(out/'d/anchor-tideway/rules.jsonl.gz','rt'):
    e=json.loads(l)
    if e.get('kind') in('ship.anchored','captain.state') and e['tick']>24000: print(e['tick'],e['kind'],e['text'][:120])
