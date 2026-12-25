# pictures near the line, shuffled, some with nobody in them: looked at first, the key read after
import random,contextlib
from lib import *
rnd=random.Random(int(sys.argv[1])); keyf=open("/tmp/probes/p19/key_%s.txt"%sys.argv[1],"w"); jobs=[]
for hour,mi in ((12,0),(19,35)):
    for gl,ds in (("none",(4000,4500,5500,6500)),("low",(10000,11000,12000)),("high",(11000,12000,13000))): 
        for d in ds: jobs.append((hour,mi,gl,d,(37.0,-0.5),90.,True))
for gl,ds in (("none",(3000,4500)),("low",(4500,9000)),("high",(9000,))):
    for d in ds: jobs.append((12,0,gl,d,(37.45,-0.98),0.,True))
jobs+=[(12,0,"none",4500,(37.0,-0.5),90.,False),(12,0,"low",9000,(37.0,-0.5),90.,False),(19,35,"none",4500,(37.0,-0.5),90.,False),(19,35,"low",9000,(37.0,-0.5),90.,False),(12,0,"none",3000,(37.45,-0.98),0.,False)]
rnd.shuffle(jobs)
for n,(hour,mi,gl,d,pos,brg0,there) in enumerate(jobs):
    w=world(pos=pos,hour=hour,minute=mi); face=40.
    if pos[0]>37.2: face=(brg0-90.)%360
    put(w,"frigate","france",at(w,90+face,d),"patrolling off Cartagena within 5 miles",name="Fly"); w.run(60)
    m=ask(w,"0",deck=True)
    if isinstance(m,str) or not m[1]["snapshot"]["ships"]: print(n,"no ship",hour,gl,d,m if isinstance(m,str) else "",file=keyf); continue
    s=m[1]["snapshot"]["ships"][0]; b=math.degrees(math.atan2(s["at"][1],s["at"][0])); half={"none":38,"low":5,"high":2}[gl]*.8
    m=ask(w,"%.2f"%((b+rnd.uniform(-half,half))%360),deck=True,glass=gl); req=m[1]
    g=draw(req if there else without(req)); fr=g["record"]["gl"]["in_frame"] or {}
    D=0; pk=(0,0)
    if there:
        g0=draw(without(req)); X=np.abs(g["img"][30:]-g0["img"][30:]).max(2); D=int(X.max()); ys,xs=np.nonzero(X>=max(6,.5*D)); pk=(int(np.median(xs)),int(np.median(ys))+30) if len(xs) else (0,0)
    save(g,"bl_%s_%02d"%(sys.argv[1],n)); print(n,"hour",hour,gl,d,"land" if pos[0]>37.2 else "","THERE" if there else "nobody","at",pk,"greatest",D,"strong",fr.get("strong"),{k:fr.get(k) for k in ("shown","hidden","far")},file=keyf,flush=True)
print("done",n+1)
