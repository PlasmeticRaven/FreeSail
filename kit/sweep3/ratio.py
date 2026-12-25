import sys,os; root=sys.argv[1]; lim=float(sys.argv[2]); sys.path.insert(0,root); os.chdir(root)
import yaml,glob; from freesail.world.chart import load_chart
c=load_chart("atlantic-east"); n=0; R=[]
raw={}
for f in glob.glob("data/charts/features/*.yaml"):
    for x in yaml.safe_load(open(f,encoding="utf-8"))["features"]: raw[x["id"]]=x
for p in sorted(glob.glob("data/ports/*.yaml")):
    d=yaml.safe_load(open(p,encoding="utf-8")); a=d["anchorage"]; fid=a.get("feature")
    if not fid or raw[fid].get("depth_fathoms") is None: print("no figure",d["id"],fid); continue
    F=float(raw[fid]["depth_fathoms"]); D=c.depth_at(c.features[fid].position)/1.8288; n+=1; R.append((D/F,d["id"],fid,F,round(D,1)))
print(n,"ports with a figure")
for r in sorted(R):
    if r[0]<lim: print(f"{r[0]:.2f}",*r[1:])
print("over", [ (f"{r[0]:.2f}",)+r[1:] for r in sorted(R)[-12:]])
