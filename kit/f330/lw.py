import sys,json,re,math; sys.path.insert(0,"/home/user/wt-size")
from datetime import datetime,timedelta
from freesail.world.tide import load_tide
from freesail.world.chart import load_chart
import numpy as np
t=load_tide(); c=load_chart("atlantic-east"); R=json.load(open("/scratch/p147/f330/dangers.json"))
def spring(p):
    h=np.array([t.height_at(p,datetime(1805,3,1)+timedelta(minutes=20*k)) for k in range(0,3*24*30)]); n=len(h)//75*75; d=h[:n].reshape(-1,75); r=d.max(1)-d.min(1); top=np.argsort(-r)[:5]; low=np.argsort(r)[:5]
    return float(h.mean()),float(d.max(1)[top].mean()),float(d.min(1)[top].mean()),float(d.min(1)[low].mean())
out={}
for r,f in R:
    z,hw,lw,lwn=spring(c.features[f["id"]].position); out[f["id"]]=dict(region=r,mean=round(z,2),hws=round(hw,2),lws=round(lw,2),lwn=round(lwn,2),d=f.get("dries_m"),h=f.get("height_m"),kind=f["kind"])
json.dump(out,open("/scratch/p147/f330/levels.json","w"),indent=0)
neg=[i for i,x in out.items() if x["d"] is not None and x["d"]<0]
print("heads given as a depth:",len(neg)); print("of them where low water of springs stands 0.3 m or more over the datum:",sum(out[i]["lws"]>=.3 for i in neg))
from collections import defaultdict
g=defaultdict(list)
for i in neg: g[out[i]["region"]].append((i,out[i]["d"],out[i]["lws"]))
for k,v in g.items(): print(k,v)
print("no figure at all:",[(i,x["lws"]) for i,x in out.items() if x["d"] is None and not x["h"]])
print("dry, by little:",[(i,x["d"],x["lws"]) for i,x in out.items() if x["d"] is not None and 0<=x["d"]<=x["lws"]+.05 and x["lws"]>.25])
