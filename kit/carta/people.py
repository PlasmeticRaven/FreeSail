"""What the western Mediterranean is peopled with, eight seeds. python3 people.py ROOT"""
import sys,os,collections,re
root=sys.argv[1]; sys.path.insert(0,root); os.chdir(root)
from datetime import datetime
import yaml
from freesail.world.ports import port_files, load_port
from freesail.world.chart import load_chart
from freesail.api.session import make_world
from freesail.core.world import Scenario
seeds=[int(s) for s in (sys.argv[2].split(",") if len(sys.argv)>2 else "1,2,3,4,5,6,7,8".split(","))]
b0=yaml.safe_load(open("data/charts/manifest.yaml"))
ports=[]
for p,f in port_files().items():
    d=yaml.safe_load(open(f)); q=next((x for x in (d.get("outer_road"),d.get("anchorage"),d.get("shore")) if x and "lat_deg" in x),None)
    if q and 35<=q["lat_deg"]<=40.5 and -5<=q["lon_deg"]<=0.05: ports.append(p)
print(ports)
tot=collections.Counter()
for nation in ("britain",):
  for s in seeds:
    w=make_world(s,"data/ships/topsail-schooner.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=225.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":37.40,"lon_deg":-0.90},region="mediterranean-west",ports=ports,nation=nation,business="on",ship_heading_deg=90.0,ship_speed_kn=4.0))
    b=w.business
    for _ in range(3): w.run(600)
    k=collections.Counter(d.kind for d in b.drawn)
    mine=[(d.kind,d.intent[:90]) for d in b.drawn if "artagena" in d.intent]
    tot.update(k); tot["naming cartagena"]+=len(mine)
    print("seed",s,b.region,len(b.drawn),dict(k),mine,w.log.digest()[:12],flush=True)
print(dict(tot))
