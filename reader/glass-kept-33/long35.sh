S=SCRATCH; t=$1; cd $S/$t; cat > ../out35/l-$t.py <<'P'
import sys,io,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,'tools')
t=sys.argv[1]
import tests.test_trials_144 as T, json, pathlib
out=pathlib.Path(f'../out35/reg-{t}')
T.RG.main(['data/regatta/situations/long-passage.yaml','--agent','rules','--out',str(out),'--date','d','--saves',str(out/'saves')],out=io.StringIO())
r=json.loads((out/'d/long-passage/rules.json').read_text()); print({k:r[k] for k in('finished','ended_by','ended_tick','miles_to_go','groundings','ran_s') if k in r})
P
timeout 10000 ../v311b/bin/python ../out35/l-$t.py $t > ../out35/long-$t.txt 2>&1; touch ../out35/long-$t.done
