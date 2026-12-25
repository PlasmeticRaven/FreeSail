import json,os,math,glob,sys
S="/scratch/p147/sweep/"
R=(50.14536,-5.03324)
for f in sorted(glob.glob(S+"*prize-home*.json")):
    n=os.path.basename(f)[:-5]
    if not n.startswith(("dart9","fal9","course","reach-q","reach-s")): continue
    d=json.load(open(f)); tr=[(p[0],p[2].get("deux-freres"),p[1]) for p in d["track"]]
    near=min(((math.hypot((q[0]-R[0])*111120,(q[1]-R[1])*71200),t) for t,q,_ in tr if q),default=None)
    last=[(t,q) for t,q,_ in tr if q][-1]; still=next((a[0] for a,b in zip(tr,tr[1:]) if a[1] and b[1] and a[1]==b[1] and a[0]>20000),None)
    print(n,d["digest"],"| prize near rock %.0f m at %d"%near,"| still from",still,"| last seen",last,"| ship end",[round(x,5) for x in d["end"]])
    for e in d["events"]:
        if "gone down" in e[3] or e[2] in("ship.aground","ship.anchored") : print("     ",e[0],e[2],e[3][:120])
