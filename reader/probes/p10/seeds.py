import sys,os; sys.path[:0]=[".","tests"]
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import business as B
from freesail.world.ports import port_files, load_port
from freesail.world.ships import land_crossing
import collections
sc0=dict(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.,wind_speed_kn=14.,gustiness=0.,variability=0.,position={"lat_deg":49.9,"lon_deg":-2.4},region="channel-mid",nation="britain",business="on",ship_heading_deg=110.,ship_speed_kn=5.)
import freesail.world.chart as Ch
m=Ch.load_manifest()["regions"]["channel-mid"]["bounds"]; print(m)
c=Ch.load_chart("atlantic-east"); s,n,w_,e=(m[k] for k in("south","north","west","east")) if isinstance(m,dict) else m
ids=[p for p,f in port_files().items() if (lambda q:s<=q.lat_deg<=n and w_<=q.lon_deg<=e)(load_port(f,c).outer_road.position)]
print("ports",ids); tot=0; ref=collections.Counter()
put=B.Business._put
def p2(self,kind,*a,**k):
    v=put(self,kind,*a,**k)
    if v is None and kind=="trade": ref[(k.get("departing","edge"),a[4])]+=1
    return v
B.Business._put=p2
for seed in range(1,9):
    try: w=make_world(seed,"data/ships/topsail-schooner.yaml",Scenario(ports=ids,**sc0)); b=w.business
    except Exception as x: print(seed,repr(x)[:200]); continue
    tr=[d for d in b.drawn if d.kind=="trade"]; tot+=len(tr); print("seed",seed,"trade",len(tr),"St Malo in",sum("St Malo" in (getattr(d,"words","")+str(d.to_dict())) for d in tr),"refused",sorted(b.refused),flush=True)
print(os.path.basename(os.getcwd()),"all",tot,"refusals",ref.most_common(14))
