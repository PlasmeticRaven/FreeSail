# a ship of the world's bound for Dartmouth, met near: python near.py KIND HOUR WIND HOURS [out]
from base import *
kind,hr,wind,hrs=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); out=len(sys.argv)>5
B.Business._follow=lambda s:None
w=world(ports=["dartmouth","torbay","plymouth","falmouth"],hour=hr,wind=wind,speed=0.,pos=(50.328,-3.545),region="channel-west",chart="atlantic-east"); b=w.business or B.Business(w,1.0); P=w.ports.ports["dartmouth"]
a=w.submit("let go the best bower"); w.run(600); A=P.anchorage.position
if out: v=b._put("trade",kind,"britain","Alpha",A,"bound for Falmouth","x","s",departing="dartmouth"); b._anchored_in(v,P); v.brain._business["drawn_in_port_s"]=12*3600.
else: v=b._put("trade",kind,"britain","Alpha",Position(50.24,-3.42),"bound for Dartmouth","x","s")
if v is None: print(TREE,kind,"refused"); sys.exit()
last=None; t=time.time(); g=0; crew=set(); near=9e9
for i in range(int(hrs*6)):
    w.run(600); c=getattr(v,"crew",None); cap=getattr(c,"captain",None) if c is not None else None; br=v.brain; crew.add(v.detail)
    k=(v.detail,v.done,getattr(br,"state",None),getattr(cap,"state",None),getattr(getattr(cap or br,"intent",None),"done",None)); near=min(near,bd(v.position,A)[1])
    if k!=last: print("%.1fh"%(w.clock.tick/3600),"off %.2f nm, from me %.1f"%(bd(v.position,A)[1]/1852,bd(v.position,w.position)[1]/1852),k,flush=True); last=k
ag=[(e.tick,e.text[:150]) for e in c.log if e.kind=="ship.aground"] if c is not None else []
print("END",TREE,kind,hr,wind,"out" if out else "in",a.kind,k,"off %.2f nm"%(bd(v.position,A)[1]/1852),"nearest %.2f"%(near/1852),"at",v.position,"aground",len(ag),ag[:1],"crewed" in crew,"%.0f s"%(time.time()-t))
if c is not None: print([(e.tick,e.kind,e.text[:110]) for e in c.log if e.kind.startswith(("captain.state","captain.plan","ship.anch","ship.brou","port."))][:22])
