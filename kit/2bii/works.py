import numpy as np, json, yaml, sys
sys.path.insert(0,"/home/user/wt-2bii"); import os; os.chdir("/home/user/wt-2bii")
W=yaml.safe_load(open("data/charts/works/channel-west.yaml"))["works"]
def boxes(d,CL,CO,a): return (CL>=a["south"])&(CL<=a["north"])&(CO>=a["west"])&(CO<=a["east"])
def comps(w):
    # connected water (4 ways), by row runs and union-find
    R,C=w.shape; par=[]; 
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    lab=np.zeros(w.shape,np.int32)-1; prev=[]
    for i in range(R):
        d=np.diff(np.concatenate(([0],w[i].view(np.int8),[0]))); st=np.flatnonzero(d==1); en=np.flatnonzero(d==-1); cur=[]
        k=0
        for a,b in zip(st,en):
            par.append(len(par)); me=len(par)-1
            while k<len(prev) and prev[k][1]<=a: k+=1
            q=k
            while q<len(prev) and prev[q][0]<b:
                x,y=f(prev[q][2]),f(me)
                if x!=y: par[max(x,y)]=min(x,y)
                q+=1
            cur.append((a,b,me)); lab[i,a:b]=me
        prev=cur
    m=np.array([f(x) for x in range(len(par))]+[-1]); return m[lab]
for hid in ("falmouth-helford","plymouth-cawsand","brest-iroise","roscoff","scilly"):
    a,b=np.load(f"{'/scratch/p147/2bii/'}b2i/{hid}.npz"),np.load(f"/scratch/p147/2bii/s4/{hid}.npz")
    old,new,h=a["el"],b["el"],a["h"]; R,C=old.shape; CL=(a["lat0"]+(np.arange(R)+.5)*.5)[:,None]/3600*np.ones((1,C)); CO=(a["lon0"]+(np.arange(C)+.5)*.5)[None,:]/3600*np.ones((R,1))
    print("==",hid)
    for w in W:
        m=boxes(None,CL,CO,w["area"])
        for e in w.get("except") or []: m&=~boxes(None,CL,CO,e["box"])
        o=m&(old<0); n=o&(new>=0)
        if n.sum(): print(f"   work {w['id']:38s} water {int(o.sum()):5d} -> land {int(n.sum()):5d}; of it the model stands over the highest tide {int((n&(h>0)).sum())}; mean height at the datum {new[n].mean():.1f} m")
    for tag,z in (("2b-i",old),("step 4",new)):
        l=comps(np.nan_to_num(z,nan=5)<0); ids,c=np.unique(l[l>=0],return_counts=True); s=np.sort(c)[::-1]
        print(f"   {tag}: water bodies {len(c)}; of 100 cells or more {int((c>=100).sum())}: {s[:9].tolist()}")
