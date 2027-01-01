"""V56: the tender's scenario at night, our signal and her answer, lit, saved by one build and opened by the other. save|open FILE [SCENARIO]"""
import sys; A=sys.argv[:]; sys.argv=[A[0],"none",A[2]]
sys.path[:0]=[__file__.rsplit("/",1)[0]+"/../p54"]
import json, shutil, tempfile
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import signals as S
def sig(log,n=0): return [(e.tick,e.kind,e.text[:170]) for e in list(log)[n:] if e.kind.startswith("signal.")]
R=lambda w: w.vessels.find("Raven")
if A[1]=="save":
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    sf=load_scenario(A[3]); w=make_scenario_world(sf); begin(w,sf); w.run(120); w.submit("hoist the stern lantern"); w.world_order('ship "Raven": order hoist the stern lantern'); w.submit("make the signal to tack"); w.run(1200); print(sig(w.log)); print("hers",sig(R(w).crew.log) if R(w).crew else None)
    replay.save_to_file(w,A[2]); json.dump({"d":w.log.digest(),"h":R(w).crew.log.digest() if R(w).crew else "","log":[[e.tick,e.kind,e.text] for e in w.log.all()]},open(A[2]+".p","w"))
else:
    f=Path(A[2]); p=json.load(open(A[2]+".p")); j=Path(tempfile.mkdtemp()); shutil.copy(f,j)
    for g in (f,j/f.name):
        w,r=replay.load_report(g,ship_factory); L=[[e.tick,e.kind,e.text] for e in w.log.all()]
        print("\nopened by",r.how,"| our log the same:",w.log.digest()==p["d"],"hers:",(R(w).crew.log.digest() if R(w).crew else "")==p["h"]); print(r.words); print("first apart:",next(((a,b) for a,b in zip(p["log"],L) if a!=b),None)); n=len(w.log); print("now:",w.submit("make the signal to wear").text[:80]); w.run(900); print("played on:",sig(w.log,n)[-4:],"fault",w.fault)
