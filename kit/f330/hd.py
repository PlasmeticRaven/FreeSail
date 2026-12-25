import json,yaml,glob,os,sys,re
L=json.load(open("/scratch/p147/f330/levels.json")); regs=sys.argv[1].split(","); n=int(sys.argv[2]) if len(sys.argv)>2 else 600
for f in sorted(glob.glob("data/charts/features/*.yaml")):
    r=os.path.basename(f)[:-5]
    if r not in regs: continue
    txt=open(f,encoding="utf-8").read(); d=yaml.safe_load(txt); fs=d["features"] if isinstance(d,dict) and "features" in d else d
    for x in fs:
        l=L.get(x["id"])
        if not l: continue
        if x.get("dries_m") is None and (x.get("height_m") or 0)>0: continue
        m=re.search(r"id: "+re.escape(x["id"])+r"\n(?:.*\n){0,12}?\s*dries_m: ([^\n]*)",txt); 
        print(f"\n## {r} {x['id']} {x['kind']} dries {m.group(1) if m and x.get('dries_m') is not None else None} h {x.get('height_m')} ext {x.get('extent_m')} {x.get('extent_by')} | LWS {l['lws']} mean {l['mean']} HWS {l['hws']}\nS: {str(x['source'])[:n]}\nF: {str(x.get('fix') or '')[:220]}\nW: {str(x.get('says') or '')[:330]}")
