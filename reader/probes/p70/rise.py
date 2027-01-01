"""V69: the made rises from nearer and other sides; and every day's mark beside the package's first hash but for its rises: ROUTE write FILE | read FILE."""
from shot import *; import json
N=datetime(1805,6,14,10,0)
if sys.argv[1]=="pics":
    for tag,fid,b,nm,g in (("galeras","galeras-castle",175,1.2,"low"),("dover","dover-castle",150,0.7,"none"),("stiff","stiff-light",20,1.2,"low"),("heve","la-heve-lights",250,1.0,"low"),("catherine","st-catherines-oratory",200,2.0,"low"),("rame","rame-church",200,1.0,"low")):
        w=world(off(fid,b,nm),N); shot(w,"r-"+tag,CH.features[fid].position,g)
else:
    out={}
    for k in ("eddystone","pendennis-castle","st-mawes-castle","bishop-rock","casquets-lights","palma-cathedral","deal-castle","cordouan","the-four","wolf-rock","peninnis-mill","dover-castle"):
        if k not in CH.features: continue
        w=world(off(k,200,0.8),N); out[k]=[[m["at"],m.get("turn"),[s for s in m["solids"] if s["t"]!="hill" and not(s["t"]=="turned" and s["c"] in("land","earth"))]] for m in served(w).get("marks",[])]
    f=Path(sys.argv[2])
    if sys.argv[1]=="write": f.write_text(json.dumps(out)); print(len(out),sum(map(len,out.values())))
    else: old=json.loads(f.read_text()); new=json.loads(json.dumps(out)); print("places",len(new),"marks",sum(map(len,new.values())),"the same",[k for k in new if new[k]==old[k]]==list(new),[k for k in new if new[k]!=old[k]])
if sys.argv[1]=="read":
    for k in new:
        for a,b in zip(old[k],new[k]):
            if a!=b: print(k,a[0],"place/turn same",a[:2]==b[:2],"solids",len(a[2]),len(b[2]),[(x,y) for x,y in zip(a[2],b[2]) if x!=y][:1])
