"""Saves of every boat's case, made on the tree it is run in: old_make.py DIR. Each then plays on here for twenty minutes, and the log's digest is kept."""
import os,sys,json; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play"); import fight as F
from freesail.core import replay
D=sys.argv[1]; os.makedirs(D,exist_ok=True); out={}
KINDS=sys.argv[2].split(",") if len(sys.argv)>2 else "smack bilander merchant-brig topsail-schooner corvette-20 frigate-36 seventy-four polacre-of-war".split()
def on(w): w.run(1200); return [len(w.log),w.log.digest()[:16]],w.submit("the boat").text
for k in KINDS:
    for what in ("in","errand","tow","captain"):
        w=F.begin(("c-" if what=="tow" else "b-")+k); w.run(600); said=[]
        bs=[b.name for b in w.ship.spec.boats]; filed=[b.name for b in w.ship.spec.boats if b.file]
        o=[]
        if what=="errand": o=["send the boat to the merchant brig with "+next(r for r in ("the boatswain","the mate","the master") if w.people.find(r))]
        if what=="tow": o=["tow her with the boat to the NE"]
        if what=="captain": o=[f"go to {filed[0]}" if filed else f"go to {bs[0]}","give way","pull for SE"]
        for t in o: e=w.submit(t); said.append((t,e.kind=="order.rejected",e.text[:150]))
        w.run(240); p=f"{D}/{k}-{what}.json"; replay.save_to_file(w,p); tick=w.clock.tick; d=w.log.digest()[:16]
        r,b=on(w); out[f"{k}-{what}"]=dict(tick=tick,digest=d,on=r,boat=b,said=said,nofile=[x for x in bs if x not in filed],followed=str(w.followed)); print(k,what,tick,d,r,"| no file:",out[f"{k}-{what}"]["nofile"],"|",[s for s in said if s[1]][:1]); sys.stdout.flush()
json.dump(out,open(D+"/index.js","w"))
