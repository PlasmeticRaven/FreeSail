import sys,yaml,glob,json,re
sys.path.insert(0,"/home/user/wt-290")
from freesail.world.chart import load_chart
c=load_chart("atlantic-east"); D={f.id for f in c.features.values() if f.is_ground and f.head_above_datum_m() is not None}
R=[]
for p in sorted(glob.glob("/home/user/wt-290/data/charts/features/*.yaml")):
    for f in yaml.safe_load(open(p,encoding="utf-8"))["features"]:
        if f["id"] in D: R.append((p.split("/")[-1][:-5],f))
json.dump(R,open("/scratch/p147/f330/dangers.json","w"),ensure_ascii=False)
lo,hi=int(sys.argv[1]),int(sys.argv[2]); S=[x for x in R if x[1].get("extent_m")]
print(len(R),len(S))
for r,f in S[lo:hi]:
    s=re.sub(r"\s+"," ",str(f.get("source") or "")); x=re.sub(r"\s+"," ",str(f.get("fix") or ""))
    print("%s|%s|%s e%s d%s h%s\n  S %s\n  F %s"%(r[:9],f["id"],f["kind"],f.get("extent_m"),f.get("dries_m"),f.get("height_m"),s[:430],x[:230]))
