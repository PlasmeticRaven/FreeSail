"""Level 2: each piece of 15 cells or more the raise cut from the sea, its sill before and after, and the tide there."""
import sys, os, numpy as np, json
from multiprocessing import Pool
B="/scratch/p147/2bii/"
src=open(B+"works.py").read(); exec(src[src.index("def comps"):src.index("for hid in")])
A={t:np.load(f"{B}l2-{t}.npz") for t in ("old","new")}; Z={t:np.nan_to_num(A[t]["z"].astype(np.float32),nan=99.) for t in A}; la0,lo0=int(A["old"]["lat0"]),int(A["old"]["lon0"]); R,C=Z["old"].shape
def run(arg):
    t,ids,sea=arg; f=Z[t].ravel(); order=np.argsort(f,kind="stable"); order=order[f[order]<8]; par=list(range(R*C)); on=bytearray(R*C); left=set(range(len(ids))); tags={}
    for k,x in enumerate(ids): tags.setdefault(x,set()).add(k)
    tags[sea]={-1}; out={}
    def find(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for x in order.tolist():
        on[x]=1; r=find(x); j=x%C
        for y in ((x-1) if j else -1,(x+1) if j<C-1 else -1,x-C,x+C):
            if 0<=y<R*C and on[y]:
                q=find(y)
                if q!=r:
                    tq,tr=tags.get(q),tags.get(r); par[q]=r
                    if tq:
                        s=tags.pop(q)|(tags.pop(r) if tr else set()); tags[r]=s
                        if -1 in s:
                            for k in list(left):
                                if k in s: left.discard(k); out[k]=(float(f[x]),(la0+(x//C+.5)*3)/3600,(lo0+(x%C+.5)*3)/3600)
        if not left: break
    return out
if __name__=="__main__":
    o,n=np.nan_to_num(A["old"]["z"],nan=5)<0,np.nan_to_num(A["new"]["z"],nan=5)<0; lo,ln=comps(o),comps(n); mo=np.bincount(lo[lo>=0]).argmax(); mn=np.bincount(ln[ln>=0]).argmax()
    cut=(lo==mo)&n&(ln!=mn); ids,k=np.unique(ln[cut],return_counts=True); P=[]
    for i,m in sorted(zip(ids,k),key=lambda t:-t[1]):
        if m>=15:
            q=np.argwhere(ln==i); d=Z["new"][q[:,0],q[:,1]]; b=q[d.argmin()]; P.append((int(m),int(b[0])*C+int(b[1]),float(-d.min())))
    sea=int(np.argmin(np.where(ln==mn,Z["new"],99))); print(R,C,"pieces",len(P),flush=True)
    with Pool(2) as p: a,b=p.map(run,[(t,[x for _,x,_ in P],sea) for t in ("old","new")])
    sys.path.insert(0,"/home/user/wt-step4"); os.chdir("/home/user/wt-step4")
    from freesail.world.tide import load_tide
    from freesail.world.geo import Position
    from freesail.world import regimes as G
    t=load_tide()
    for i,(m,x,d) in enumerate(P):
        la,lg=(la0+(x//C+.5)*3)/3600,(lo0+(x%C+.5)*3)/3600; g=lambda r:"none" if r is None else "%5.1f at %.4f N %.4f W"%(-r[0],r[1],-r[2])
        print("%4d cells, %.1f m deep at %.4f N %.4f W | %s | %s | tide %.1f..%.1f"%((m,d,la,-lg,g(a.get(i)),g(b.get(i)))+tuple(G.tide_span(t,Position(la,lg)))))
