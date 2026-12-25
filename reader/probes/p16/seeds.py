# the western Channel peopled: python seeds.py FROM TO
from base import *
ids=ports_in("channel-west"); print(TREE,ids,flush=True)
put=B.Business._put; log=[]
def p2(self,kind,*a,**k):
    v=put(self,kind,*a,**k); log.append((kind,v is not None,k.get("departing") or "edge",a[4])); return v
B.Business._put=p2
T=collections.Counter(); H=collections.Counter(); R=collections.Counter()
for seed in range(int(sys.argv[1]),int(sys.argv[2])):
    log.clear(); w=world(seed,business="on",ports=ids,speed=2.); T.update(d.kind for d in w.business.drawn)
    for k,ok,dep,it in log:
        if k!="trade": continue
        inn=it.endswith(" Dartmouth"); out=dep=="dartmouth"
        if ok: H["trade"]+=1; H["in"]+=inn; H["out"]+=out
        else: R["all"]+=1; R["in"]+=inn; R["out"]+=out
    print(seed,[ (l[2],l[3]) for l in log if l[0]=="trade" and l[1] and (l[2]=="dartmouth" or l[3].endswith(" Dartmouth"))],flush=True)
print(TREE,"drawn",dict(T),"| trade",dict(H),"| refused tries",dict(R))
