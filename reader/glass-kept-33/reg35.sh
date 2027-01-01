S=SCRATCH; cd $S
for t in c0 c1 cm; do cd $S/$t; timeout 3000 ../v311b/bin/python - $t <<'P' > ../out35/reg-$t.txt 2>&1
import sys,io,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,'tools')
t=sys.argv[1]
import tests.test_trials_144 as T, json, pathlib
out=pathlib.Path(f'../out35/reg-{t}')
print(T.RG.main(['data/regatta/situations/anchor-tideway.yaml','--agent','rules','--out',str(out),'--date','d','--saves',str(out/'saves')],out=io.StringIO()))
r=json.loads((out/'d/anchor-tideway/rules.json').read_text()); print({k:r[k] for k in('finished','ended_by','ended_tick','groundings','ran_s') if k in r})
P
done; touch $S/out35/reg.done
