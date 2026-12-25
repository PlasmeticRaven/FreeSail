S=/scratch; cd $S/m315
ls data/scenarios/*.yaml | xargs -n1 basename | sed 's/.yaml//' > $S/scen315.txt
python3 - <<'P' > $S/scen315o.txt
import json,os
S="/scratch"
n=[x.strip() for x in open(S+"/scen315.txt")]
w=lambda x: json.load(open(f"{S}/day/w1_{x}.json"))["wall"] if os.path.exists(f"{S}/day/w1_{x}.json") else 100
print("\n".join(sorted(n,key=w,reverse=True)))
P
cat $S/scen315o.txt | xargs -P 2 -I{} sh -c "[ -s $S/day/m1_{}.json ] || $S/venv311/bin/python $S/e315.py $S/day/m1_{}.json {} 24 plain" > $S/E315.txt 2>&1; date -u > $S/E315.done
