import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play"); import fight as F
from pathlib import Path
from freesail.core import replay; from freesail.api.session import ship_factory
D=Path("/tmp/claude-0/s/268865888708/scratchpad")
def dig(w): return {h:(len(x.log),x.log.digest()[:12]) for h,x in w.hulls.items()}
def on(w): w.run(900); a=(round(w.ship.dyn.speed*1.944,2),w.submit("the boat").text[-70:]); b=w.submit("the boat alongside").text[:70]; w.run(60); return a,b,w.submit("the boat").text[-40:],dig(w)
def read(p,d,ref):
    for road in ("load",replay.BY_TRANSCRIPT,replay.BY_ACTS,"load, no checkpoint"):
        words=[]
        if road=="load, no checkpoint":
            c=p.with_suffix(".checkpoint"); c.rename(str(c)+".x")
            try: w,r=replay.load_report(p,ship_factory)
            finally: Path(str(c)+".x").rename(c)
            words=r.words
        elif road=="load": w,r=replay.load_report(p,ship_factory); words=r.words if "another build" in " ".join(r.words) else []
        else: w=replay.replay(replay.load_file(p),ship_factory,road=road)
        s=d is None or dig(w)==d; r2=on(w); print("   ",road,"same" if s else "PARTS","| on:", "same" if ref is not None and r2==ref else r2[:3],"|"," ".join(words)[-330:])
if sys.argv[1]=="self":
    for s in ("corvette-20","seventy-four","topsail-schooner"):
        w=F.begin("c-"+s); w.run(60); w.submit("tow her with the boat to the NE"); w.run(600); d=dig(w); p=replay.save_to_file(w,D/f"t-{s}.json"); ref=on(w); print(s,ref[:3]); read(Path(p),d,ref)
if sys.argv[1]=="make":
    w=F.begin("c-polacre-of-war"); w.run(60); w.submit("tow her with the boat to the NE"); w.run(600); replay.save_to_file(w,D/"t-old.json"); print("trunk made",w.submit("the boat").text)
if sys.argv[1]=="old": print("trunk's tow on the hash"); read(D/"t-old.json",None,None)
