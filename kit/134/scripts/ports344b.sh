S=/scratch; cd $S; mkdir -p p344
$S/venv311/bin/python - <<'P' > p344b.lst
import json
d=json.load(open('/scratch/marks344.json'))
fig=dict(brest=0.2,ferrol=0.05,lisbon=0.2,paimboeuf=0.3,setubal=0.05,trapani=0.3,dartmouth=0.05,morlaix=0.05,oporto=0.2,palma=0.05,poole=0.05,rochefort=0.05,santander=0.1)
fig.update({'civita-vecchia':0.1,'port-mahon':0.2,'st-marys':0.2,'st-peter-port':0.15,'st-malo':0.05})
rows=[]
for k,m in fig.items():
    w=int((float(d[k]["course"] or 180)+180)%360)
    rows+= [(k,"now",w),(k,m,w)]
for k in ('portsmouth','torbay','weymouth','le-havre','palermo','syracuse','st-helier','lampedusa','san-fiorenzo'):
    w=int((float(d[k]["course"] or 180)+180)%360)
    rows+= [(k,"now",w),(k,0.2,w)]
for r in rows: print(*r)
P
cat p344b.lst | xargs -P 2 -L 1 sh -c 'cd /scratch/trkC; LOG=1 TRK=1 OUT=9000 timeout 400 /scratch/venv311/bin/python ../out344.py $0 $1 $2 12 > ../p344/$0_$1_$2.txt 2>&1'
date -u > p344.done
