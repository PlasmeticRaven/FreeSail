import sys,os,yaml,glob,re; root="/home/user/wt-roads"; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail.world.ports import load_port, port_files
c=load_chart("atlantic-east"); FM=1.8288; F={}
for p in glob.glob("data/charts/features/*.yaml"):
    d=yaml.safe_load(open(p,encoding="utf-8")); fs=d["features"] if isinstance(d,dict) else d
    for f in fs: F[f["id"]]=f
L=[]
for k,p in port_files().items():
    a=load_port(p,c).anchorage; f=F[a.feature_id]; fig=(a.depth_m/FM if a.depth_m else f.get("depth_fathoms")); w=c.depth_at(a.position)/FM
    if fig and w<fig and fig-w>max(1.0,.25*fig): L.append((k,a.feature_id,fig,w,f))
if __name__=="__main__":
    lo,hi=int(sys.argv[1]),int(sys.argv[2]); print(len(L))
    for k,i,fig,w,f in L[lo:hi]:
        s=str(f.get("source")); print(f"## {k} | {i} | {fig:.1f} for {w:.1f} | fix: {str(f.get('fix'))[:150]} | {s[:430]}")
