"""The choice among a cycling search's marks: the first that crosses nothing (2eb4cb06) beside the first that
keeps the search's offing (new). How near the land each passes."""
import sys, os, json, random; sys.path.insert(0,"/scratch"); sys.path.insert(0,os.getcwd())
import hl; from hl import *
def near(ch,s,marks,e):
    P=[s,*[m[1] for m in marks],e]; best=99.0
    for a,b in zip(P,P[1:]):
        h=ch.line_shore(a,b,6*NM,skip_start_m=units.CABLE,skip_end_m=units.CABLE)
        if h is not None: best=min(best,0.0 if h[2] else h[0]/NM)
    return round(best,2)
def old(self,start,marks,end,*a,**k):
    for n in [*range(1,len(marks)+1),0]:
        L=[start,*(m[1] for m in marks[:n]),end]
        if all(self._crosses_nothing(x,y) for x,y in zip(L,L[1:])): return marks[:n]
    return marks
def work(seed):
    w=W["w"]; pl=C.Planner(w); r=random.Random(seed); a,b,c,d=W["b"]; out=[]; n=0; NEW=C.Planner._fewest_that_serve; hit=[]
    def few(self,s,m,e,*x,**k): hit.append(1); return NEW(self,s,m,e,*x,**k)
    def pt(l,o):
        while True:
            p=Position(round(r.uniform(a,b),2),round(r.uniform(c,d),2))
            try:
                if sea(w.chart,p,l,o): return p
            except Exception: pass
    for _ in range(60):
        s,e=pt(20,3*NM),pt(5,300)
        if pl.clear(s,e): continue
        n+=1; hit.clear(); C.Planner._fewest_that_serve=few; new=pl._round_headland(s,e)
        if hit:
            C.Planner._fewest_that_serve=old; o=pl._round_headland(s,e)
            f=lambda m:(len(m),bool(crosses(w,s,m,e)),near(w.chart,s,m,e),[q[0] for q in m])
            out.append(((s.lat_deg,s.lon_deg),(e.lat_deg,e.lon_deg),f(o),f(new)))
        C.Planner._fewest_that_serve=NEW
    return n,out
if __name__=="__main__":
    tot=0; A=[]
    for reg in ("channel-west","channel-east","biscay-north","strait"):
        with Pool(4,initializer=init,initargs=(reg,)) as p: R=p.map(work,range(60))
        n=sum(x[0] for x in R); rows=[y for x in R for y in x[1]]; tot+=n; A+=rows
        print(reg,"blocked",n,"cycling",len(rows),flush=True)
        for y in rows:
            if y[2]!=y[3] or not y[3][1]: print("  ",y)
    print("blocked",tot,"cycling",len(A),"off the land old",sum(not y[2][1] for y in A),"new",sum(not y[3][1] for y in A),"changed",sum(y[2]!=y[3] for y in A))
