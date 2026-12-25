import yaml,glob,os
os.chdir("/home/user/wt-h2")
F={}
for p in glob.glob("data/charts/features/*.yaml"):
    d=yaml.safe_load(open(p,encoding="utf-8")); fs=d["features"] if isinstance(d,dict) else d
    for f in fs: F[f["id"]]=(os.path.basename(p),f)
for port in "arrecife bougie boulogne cabras ceuta djidjelli lampedusa lipari".split() if __import__("sys").argv[1]=="1" else "lisbon marsaxlokk milazzo rosas santa-cruz-de-la-palma scilla ustica villefranche".split():
    d=yaml.safe_load(open(f"data/ports/{port}.yaml",encoding="utf-8"))
    print("=====",port)
    for k in ("anchorage","mooring","outer_road"):
        a=d.get(k) or {}; print(" ",k,{x:y for x,y in a.items() if x not in("says",)})
        if a.get("feature") in F and k=="anchorage":
            b,f=F[a["feature"]]; print("   F",b,f.get("name"),f.get("lat_deg"),f.get("lon_deg"),"fm",f.get("depth_fathoms"),"| fix:",str(f.get("fix"))[:300],"| src:",str(f.get("source"))[:260],"| says:",str(f.get("says"))[:400])
