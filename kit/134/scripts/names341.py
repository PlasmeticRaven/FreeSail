"""How every port is found by its name as it stands, without its article, with one, and by its id: by Ports.find and by the
place an intent reads (_place_id): as it is, with 'the' off both sides (A), and by the chart's own name key both sides (B)."""
import sys, os, types, collections; sys.path[:0]=[os.getcwd(), "/scratch"]
from datetime import datetime
from freesail.core.world import Scenario
from freesail.world import ports as PO, captains as K
from freesail.world.chart import _name_key
from tests.test_brains import FRIGATE, make_world
from tests.test_chart import WHOLE
import glob
ids=sorted(os.path.basename(p)[:-5] for p in glob.glob("data/ports/*.yaml"))
w=make_world(7, FRIGATE, Scenario(start_time=datetime(1805,6,12,10,0), wind_from_deg=270.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0, position={"lat_deg":49.5,"lon_deg":-5.5}, region=WHOLE, ports=ids, nation="britain"))
P=w.ports.ports; print(len(P),"ports")
now=PO.Ports.find
def A(self, words):
    off=lambda s: " ".join(str(s).lower().split()).removeprefix("the ")
    key=off(words)
    for p in self.ports.values():
        if key in (p.id, off(p.name)): return p
def B(self, words):
    key=_name_key(str(words))
    for p in self.ports.values():
        if key and key in (_name_key(p.id.replace("-"," ")), _name_key(p.name)): return p
ARTS=("the ","le ","la ","les ","l'","el ","il ","lo ","o ","a ","as ","os ","las ","los ","al ","gli ","i ")
def forms(p):
    n=p.name; out=[("name",n),("lower",n.lower()),("id",p.id),("id spaced",p.id.replace("-"," "))]
    if n.startswith("the "): out+=[("no article",n[4:])]
    else: out+=[("with the","the "+n)]
    low=n.lower()
    for a in ARTS[1:]:
        if low.startswith(a): out.append(("no "+a.strip(), n[len(a):]))
    if "," in n: out.append(("before the comma", n.split(",")[0])); 
    if n.startswith("the ") and "," in n: out.append(("no article, before the comma", n[4:].split(",")[0]))
    return out
def place(words):
    try: return K._place_id(w, words)
    except ValueError: return "RAISES"
res={}
for tag,fn in (("now",now),("A",A),("B",B)):
    PO.Ports.find=fn
    for p in P.values():
        for how,words in forms(p):
            q=w.ports.find(words); res[(p.id,how,words,tag)]=(q.id if q else None, place(words))
keys=[k[:3] for k in res if k[3]=="now"]
print("port | how | words | now | A | B     (find / place an intent reads)")
c=collections.Counter()
for k in keys:
    a,b,d=(res[(*k,t)] for t in ("now","A","B"))
    c[("now ok" if a[0]==k[0] else "now MISSED", "A ok" if b[0]==k[0] else "A MISSED", "B ok" if d[0]==k[0] else "B MISSED")]+=1
    if not(a==b==d) or a[0]!=k[0] or any(x[0] not in (None,k[0]) for x in (a,b,d)): print(" | ".join([*k, *("%s/%s"%x for x in (a,b,d))]))
print(c)
# would a port now take a name that is another feature's or another port's?
