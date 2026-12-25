import numpy as np, sys, os, re
src=open("/scratch/p147/2bii/works.py").read(); exec(src[src.index("def comps"):src.index("for hid in")])
sys.path.insert(0,"/home/user/wt-2bii"); os.chdir("/home/user/wt-2bii")
from freesail.world.chart import load_chart
from freesail.world.ports import load_port, port_files
c=load_chart("channel-west"); F=[(f.id,f.lat_deg,f.lon_deg) for f in c.features.values()]
for pid in ("falmouth","plymouth","brest","roscoff","st-marys","morlaix"):
    p=load_port(port_files()[pid],c)
    for k in ("outer_road","anchorage","mooring","shore"):
        q=getattr(p,k,None)
        if q is not None: F.append((f"PORT {pid} {k}",q.position.lat_deg,q.position.lon_deg))
B="/scratch/p147/2bii/"
for hid in ("falmouth-helford","plymouth-cawsand","brest-iroise","roscoff","scilly"):
    a,b=np.load(f"{B}b2i/{hid}.npz"),np.load(f"{B}s4/{hid}.npz"); old,new=np.nan_to_num(a["el"],nan=5),np.nan_to_num(b["el"],nan=5); R,C=old.shape
    lo,ln=comps(old<0),comps(new<0); mo=np.bincount(lo[lo>=0]).argmax(); mn=np.bincount(ln[ln>=0]).argmax()
    cut=(lo==mo)&(new<0)&(ln!=mn); ids,n=np.unique(ln[cut],return_counts=True); joined=int(((lo!=mo)&(old<0)&(ln==mn)).sum())
    print(f"== {hid}: cells of the sea's own water now cut off {int(cut.sum())} in {len(ids)} pieces; dried {int(((lo==mo)&(new>=0)).sum())}; cells newly joined to the sea {joined}")
    for i,k in sorted(zip(ids,n),key=lambda t:-t[1])[:6]:
        if k<12: continue
        q=np.argwhere(ln==i); la=(a["lat0"]+(q[:,0]+.5)*.5)/3600; ln_=(a["lon0"]+(q[:,1]+.5)*.5)/3600; d=-new[q[:,0],q[:,1]]
        inn=[f for f,x,y in F if np.min(np.hypot((la-x)*111200,(ln_-y)*71500))<15]
        nr=min(F,key=lambda f:np.hypot((la.mean()-f[1])*111200,(ln_.mean()-f[2])*71500))[0]
        print(f"   {int(k):5d} cells, {la.min():.4f}-{la.max():.4f} N {ln_.min():.4f}..{ln_.max():.4f} W, deepest {d.max():.1f} m, mean {d.mean():.1f} m; near {nr}; the game's points in it: {inn}")
