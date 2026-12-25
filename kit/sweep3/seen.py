import sys,re,yaml,glob; sys.path.insert(0,"/KIT/sweep3"); from mover import fblock
F={p:open(p,encoding="utf-8").read() for p in glob.glob("data/charts/features/*.yaml")}
for port in sys.argv[1:]:
    P=open(f"data/ports/{port}.yaml",encoding="utf-8").read(); d=yaml.safe_load(P); fid=d["anchorage"]["feature"]
    fp=next(p for p,s in F.items() if re.search(rf"^ *- id: {re.escape(fid)}$",s,re.M)); i,j,_=fblock(F[fp],fid); print("=====",port,fp.split("/")[-1]); print(re.sub(r"\n *#.*","",F[fp][i:j]).rstrip())
    k=P.index("\nid:"); print("--- head"); print(P[max(0,k-900):k])
    for part in re.split(r"(?m)^(?=[a-z_]+:)",P):
        if re.match(r"(outer_road|anchorage|mooring|tracks|track_notes):",part): print(part.rstrip())
    for w in ("channel","marks","anchorage"): print("  W",w,":",(d.get("pilot") or {}).get("words",{}).get(w))
