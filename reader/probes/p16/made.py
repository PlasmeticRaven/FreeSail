# who is made bound for her and out of her, by the guard
from base import *
ids=ports_in("channel-west"); extra=["weymouth","poole","alderney","st-malo","st-peter-port","torbay"]; ids+=[p for p in extra if p not in ids]
w=world(ports=ids); b=w.business or B.Business(w,1.0); P=w.ports.ports; n=0
def put(pos,it,dep=""):
    global n; n+=1; return b._put("trade","merchant brig","denmark","N%d"%n,pos,it,"x","s",**({"departing":dep} if dep else {})) is not None
i=[a for a in ids if a!="dartmouth" and put(P[a].anchorage.position,"trade 60 tons of salt from %s to Dartmouth"%P[a].name,a)]
o=[a for a in ids if a!="dartmouth" and put(P["dartmouth"].anchorage.position,"trade 60 tons of salt from Dartmouth to %s"%P[a].name,"dartmouth")]
print(TREE,"in from",i); print(TREE,"out to",o)
import random; r=random.Random(5); k=ok=0; bad=[]
while k<40:
    q=Position(r.uniform(48.9,50.3),r.uniform(-5.8,-2.6))
    if not b._at_sea(q): continue
    k+=1; g=put(q,"bound for Dartmouth"); ok+=g
    if not g: bad.append("%.2f %.2f"%(q.lat_deg,q.lon_deg))
print(TREE,"at sea",ok,"of",k,bad)
