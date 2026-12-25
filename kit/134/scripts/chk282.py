import gzip,json
S="/scratch/"
for k in ("squadron","encounter","convoy-six","dispatches-falmouth"):
    a,b=[json.load(open(f"{S}day/{t}_{k}.json")) for t in ("t5","w1")]
    print("==",k,"aground t5",{n:v["h"] for n,v in a.get("aground",a.get("struck",{})).items()} if isinstance(a.get("aground",a.get("struck")),dict) else [x for x in a if "g" in x], "w1",{n:v["h"] for n,v in b.get("aground",b.get("struck",{})).items()} if isinstance(b.get("aground",b.get("struck")),dict) else "")
    for t in ("t5","w1"):
        d=json.load(gzip.open(f"{S}dl/{t}_{k}.gz"))
        P=d["player"]
        for e in P:
            if any(w in e[2].lower() for w in ("straggl","regained","struck her colours","strikes her","possession","engag","sleep")) and e[0]>7*3600:
                print("  ",t,round(e[0]/3600,2),e[1],e[2][:150])
