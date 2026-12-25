# far ships in and out of Dartmouth: python far.py HOUR WIND HOURS
from base import *
hr,wind,hrs=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]); ids=ports_in("channel-west")+["torbay","weymouth"]; ids=list(dict.fromkeys(ids)); B.Business._follow=lambda s:None
w=world(ports=ids,hour=hr,wind=wind,speed=0.,pos=(49.7,-4.5)); b=w.business or B.Business(w,1.0); P=w.ports.ports; D=P["dartmouth"]; V={}
for i,q in enumerate(((50.10,-3.30),(49.95,-3.6),(50.25,-3.2))): V["in%d"%i]=b._put("trade","merchant brig","denmark","I%d"%i,Position(*q),"bound for Dartmouth","x","s")
V["tradein"]=b._put("trade","merchant brig","britain","TI",P["torbay"].anchorage.position,"trade 60 tons of cider from Torbay to Dartmouth","x","s",departing="torbay")
for to in ("falmouth","torbay","weymouth"): V["out-"+to]=b._put("trade","merchant brig","britain","O"+to,D.anchorage.position,"trade 60 tons of cider from Dartmouth to "+P[to].name,"x","s",departing="dartmouth")
S0={k:dict(land=[],ev=None) for k in V}; t0=time.time()
for i in range(int(hrs*12)):
    w.run(300)
    for k,v in V.items():
        if v is None or v.done and S0[k]["ev"]=="done": continue
        d=w.chart.depth_at(v.position); off=bd(v.position,D.anchorage.position)[1]
        if d is not None and d<=0: S0[k]["land"].append((round(w.clock.tick/3600,1),round(v.position.lat_deg,4),round(v.position.lon_deg,4),round(-d)))
        e="done" if v.done else getattr(v.brain,"state","")
        if e!=S0[k]["ev"]: S0[k]["ev"]=e; print("%.1fh"%(w.clock.tick/3600),k,e,"%.2f nm from the anchorage"%(off/1852),str(v.plan[:1])[:60],flush=True)
for k,v in V.items(): print(TREE,hr,wind,k,"refused" if v is None else (S0[k]["ev"],"off %.2f"%(bd(v.position,D.anchorage.position)[1]/1852),"on land",len(S0[k]["land"]),S0[k]["land"][:3]))
print("%.0f s"%(time.time()-t0))
