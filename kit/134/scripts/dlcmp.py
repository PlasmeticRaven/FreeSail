import gzip,json,sys,collections
S="/scratch/dl/"
for k in sys.argv[1:]:
    a,b=[json.load(gzip.open(f"{S}{t}_{k}.gz")) for t in ("t5","w1")]
    print("=====",k,"player",a["me"])
    for name in a["hulls"]:
        x,y=a["hulls"][name],b["hulls"].get(name,[]); i=next((i for i,(p,q) in enumerate(zip(x,y)) if p!=q),None)
        print(name,len(x),len(y),"first differs",None if i is None else (x[i][0],round(x[i][0]/3600,2)))
    x,y=a["player"],b["player"]; i=next((i for i,(p,q) in enumerate(zip(x,y)) if p!=q),None)
    if i is None: continue
    for t,z in (("trunk",x),("cure",y)):
        print("--",t); K=[e for e in z[i:] if not e[1].startswith(("ship.leeway","crew.","helm.","sail.","evolution","work","weather","reckoning","order.","standing","ship.lift","navigation","log.","ship.speed","bell","watch","ship.wind"))]
        c=collections.Counter(e[1] for e in z[i:]); print(dict(c.most_common(30)))
        for e in K[:int(N)] if (N:=26) else []: print("  ",e[0],round(e[0]/3600,2),e[1],e[2][:170])
