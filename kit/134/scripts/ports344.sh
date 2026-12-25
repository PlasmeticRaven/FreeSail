S=/scratch; cd $S; mkdir -p p344; rm -f p344/*.txt
$S/venv311/bin/python - <<'P' > p344.lst
import json
d=json.load(open('/scratch/marks344.json'))
for k,v in sorted(d.items()):
    if v.get("today") is None or v["n"]==1: continue
    c=float(v["course"] or 180)
    for off in (180,90,270):
        w=int((c+off)%360)
        for m in ("now","0.1"): print(k,m,w)
P
wc -l p344.lst
cat p344.lst | xargs -P 3 -L 1 sh -c 'cd /scratch/trkC; LOG=1 TRK=1 OUT=9000 timeout 300 /scratch/venv311/bin/python ../out344.py $0 $1 $2 12 > ../p344/$0_$1_$2.txt 2>&1'
date -u > p344.done
