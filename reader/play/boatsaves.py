"""A save with a boat away that had no file: read by the checkpoint and by both replays, and played on. Plays and prints."""
import os,sys,json,tempfile; sys.path.insert(0,os.getcwd())
from pathlib import Path
from freesail.api.session import ship_factory
from freesail.core import replay
sys.path.insert(0,"reader/play"); import fight as F
T=Path(tempfile.mkdtemp())
def dig(w): return {h:(len(x.log),x.log.digest()[:12]) for h,x in w.hulls.items()}
def on(w):
    w.run(120); a=w.submit("come alongside").text[:90]; w.run(900); return a, w.submit("the boat").text[-70:], w.submit("where am I").text[-60:], dig(w)
for ship,boat in (("corvette-20","the jolly boat"),("topsail-schooner","the yawl"),("seventy-four","the barge"),("frigate-36","the pinnace"),("merchant-brig","the long-boat")):
  for what in ("pulling","towing"):
    def play():
        w=F.begin(("b-" if what=="pulling" else "c-")+ship); w.run(600)
        for t in ((f"go to {boat}","give way","pull for SE") if what=="pulling" else (f"tow her with {boat} to the NE",)):
            e=w.submit(t); 
            if e.kind=="order.rejected": print("   refused",t,e.text[:200])
        w.run(240); return w
    w=play(); d=dig(w); p=replay.save_to_file(w,T/"a.json"); ref=on(w); out=[]
    for road in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS):
        if road=="checkpoint": a,rep=replay.load_report(p,ship_factory); how=rep.how
        else: a=replay.replay(replay.load_file(p),ship_factory,road=road); how=road
        s=dig(a)==d; r=on(a); out.append(f"{how}: {'same' if s else 'PARTS'}, played on {'same' if r==ref else 'PARTS '+str(r)[:200]}")
    print(ship,boat,what,"|"," | ".join(out),"|",ref[:3]); sys.stdout.flush()
