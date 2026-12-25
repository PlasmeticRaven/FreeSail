import sys,os,re,json; sys.path.insert(0,"."); 
from freesail.world.chart import load_chart
from freesail.world.geo import bearing_and_distance
c=load_chart("atlantic-east")
import yaml,glob
rows=[]
for f in sorted(glob.glob("data/charts/features/*.yaml")):
    reg=os.path.basename(f)[:-5]; d=yaml.safe_load(open(f)); fs=d["features"] if isinstance(d,dict) and "features" in d else d
    for x in fs:
        ft=c.features.get(x["id"]) if hasattr(c.features,"get") else None
        fix=str(x.get("fix") or ""); m=re.search(r"moved (?:from [^;]*?)?(\d+) m",fix)
        if m and ft is not None and ft.is_ground: rows.append((reg,x,int(m.group(1)),ft))
json.dump([[r,x["id"],n,x["lat_deg"],x["lon_deg"]] for r,x,n,_ in rows],open("/scratch/p147/f340/rows.json","w"))
print(len(rows))
for r,x,n,ft in rows:
    d=c.depth_at(ft.position)
    print(r,x["id"],n,"m; tiles",None if d is None else round(float(d),1),"dries",x.get("dries_m"),"ext",x.get("extent_m"))
