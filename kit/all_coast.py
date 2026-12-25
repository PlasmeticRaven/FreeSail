import sys, json, time
sys.path[:0]=["/home/user/FreeSail/tools","/home/user/FreeSail"]
import build_coast as bk, build_charts as bc, yaml
OLD="/scratch/p147/coast-old/"
head, manifest = bk._manifest()
res={}
def stats(F):
    return {"pieces":len(F),"rings":sum(1 for f in F if len(f["geometry"]["coordinates"])>2 and f["geometry"]["coordinates"][0]==f["geometry"]["coordinates"][-1]),"points":sum(len(f["geometry"]["coordinates"]) for f in F)}
for region, spec in manifest["regions"].items():
    t=time.time()
    old=json.load(open(OLD+f"{region}.geojson"))["features"]
    o=stats(old); o["bytes"]=len(open(OLD+f"{region}.geojson","rb").read())
    o["crossings"]=len(bk.crossings(region,spec,old)); o["meetings"]=len(bk.meetings(old))
    fig=bk.write_region(region,spec)
    new=json.load(open(f"/home/user/FreeSail/data/charts/coast/{region}.geojson"))["features"]
    n=stats(new); n["bytes"]=fig["datum"]["bytes"]
    n["crossings"]=len(bk.crossings(region,spec,new))
    n["meetings_within_level"]=sum(len(bk.meetings([f for f in new if f["properties"]["level"]==lv])) for lv in (2,3))
    n["meetings_seam"]=len(bk.meetings(new))-n["meetings_within_level"]
    n["shore"]=fig["shore"]; n["drying"]=fig["drying"]
    for key, rel in bk.paths(region).items(): spec["coast" if key=="datum" else key]=rel
    res[region]={"old":o,"new":n,"seconds":round(time.time()-t)}
    print(region, res[region], flush=True)
    json.dump(res,open("/scratch/p147/coast-all.json","w"),indent=1)
(bc.CHARTS_DIR / "manifest.yaml").write_text(head + yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8")
print("done")
