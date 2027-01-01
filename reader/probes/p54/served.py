"""V50: what the page's snapshot and the doors hold of a dark consort who answers at 1.9 miles by night. From a tree's root."""
import sys, json
sys.path[:0]=[__file__.rsplit("/",1)[0]]
from night import *
from freesail.api import queries
def look(w,tag):
    s=json.loads(json.dumps(queries.snapshot(w,10),default=str)); print("--",tag)
    for x in s.get("ships") or []: print("   ship drawn:",{k:x[k] for k in ("key","range_m","heel") if k in x},"lights",x["snap"].get("lights"),"night",x["snap"].get("night_signals"),"flags",[f for f in x["snap"].get("flags") or x["snap"].get("flying") or []][:3],"keys",list(x["snap"])[:20])
    st=s.get("strangers") or {}; print("   strangers:",json.dumps(st)[:500]); txt=json.dumps(s); print("   names in the snapshot:",{n:txt.count(n) for n in ("Harpy","brig-sloop","brig","Furet")}, "ours night:",s.get("night_signals"))
if __name__=="__main__":
    for hour,lit in ((23,0),(23,1)):
        w,c,t=scene(1.9,0,lit,hour); print("\n== hers","lit" if lit else "dark"); look(w,"before"); w.submit("make the signal to tack")
        for _ in range(14):
            w.run(60)
            if any(h.book=="answer" for h in S.vessel_locker(c).flying_now(int(w.clock.tick))): break
        w.run(60); look(w,"her answer up"); print("   last:",[e.text for e in list(w.log) if e.kind=="signal.answered"]); print("   data:",[json.dumps(e.data,default=str)[:400] for e in list(w.log) if e.kind=="signal.answered"]); w.run(900); look(w,"quarter of an hour after"); print("   lost?",[e.text for e in list(w.log) if e.kind=="lookout.lost"])
