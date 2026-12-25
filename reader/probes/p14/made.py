# who can be made for her and out of her; 30 places at sea
import sys; sys.path[:0]=[".","tests"]
exec(open("/tmp/probes/p10/seeds.py").read().split("put=B.Business._put")[0])
import random, freesail.world.ships as Sh
from freesail.world.geo import Position
allp=[p for p in port_files()]
near=[p for p in ids]+["falmouth","plymouth","dartmouth","brest","roscoff","morlaix"]
near=[p for p in near if p in allp]
from freesail.world import business as B
w=make_world(7,"data/ships/topsail-schooner.yaml",Scenario(ports=near,**(sc0|dict(business="off")))); b=w.business or B.Business(w,1.0); P=w.ports.ports; k=0
def put(pos,intent,dep=""):
    global k; k+=1
    if dep: return b._put("trade","merchant brig","denmark","N%d"%k,pos,intent,"x","s",departing=dep) is not None
    return b._put("trade","merchant brig","denmark","N%d"%k,pos,intent,"x","s") is not None
for a in near:
    if a!="st-malo": print(a,"-> her",put(P[a].anchorage.position,"trade 60 tons of salt from %s to %s"%(P[a].name,P["st-malo"].name),a),"| her ->",a,put(P["st-malo"].anchorage.position,"trade 60 tons of salt from %s to %s"%(P["st-malo"].name,P[a].name),"st-malo"),flush=True)
for q in ((48.9,-2.9),(49.3,-2.9),(49.6,-2.9),(48.95,-2.4),(49.9,-2.4),(50.2,-1.2),(50.4,-2.9)): print("verdict 10's",q,put(Position(*q),"bound for St Malo"),flush=True)
r=random.Random(5); n=ok=0; bad=[]
while n<40:
    q=Position(r.uniform(48.7,50.7),r.uniform(-3.4,-1.0))
    if not b._at_sea(q): continue
    n+=1; g=put(q,"bound for St Malo"); ok+=g; bad+=[] if g else ["%.2f %.2f"%(q.lat_deg,q.lon_deg)]
print("sea",ok,"of",n,"refused at",bad)
# the edges the business itself draws from
random.seed(1); n=ok=0
for i in range(40):
    first=b._approach(P["st-malo"])[0][1]
    for e in b._edge_points(first)[:1]: n+=1; ok+=put(e,"bound for St Malo")
print("edge points, first of each draw",ok,"of",n)
