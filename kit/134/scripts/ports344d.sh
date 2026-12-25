S=/scratch; cd $S; mkdir -p p344d
$S/venv311/bin/python - <<'P' > p344d.lst
import json
d=json.load(open('/scratch/marks344b.json'))
fig={'bougie':0.5,'maddalena':0.2,'las-palmas':0.4,'cabras':0.5,'san-sebastian-de-la-gomera':0.5,'arrecife':0.5,'alfaques':0.5,'mgarr':0.15}
for k,m in fig.items():
    w=int((float(d[k]["course"] or 180)+180)%360)
    print(k,"now",w); print(k,m,w)
P
cat p344d.lst | xargs -P 1 -L 1 sh -c 'cd /scratch/trkD; LOG=1 TRK=1 OUT=9000 timeout 400 /scratch/venv311/bin/python ../out344.py $0 $1 $2 12 > ../p344d/$0_$1_$2.txt 2>&1'
date -u > p344d.done
