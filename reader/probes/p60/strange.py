"""V56: a light that answers by a stranger's book, and what we and her captains make of it; the trunk's night opened here. `strange.py light` | `save FILE` | `open FILE`."""
import sys, json, shutil, tempfile
from pathlib import Path
sys.path[:0]=[__file__.rsplit("/",1)[0]+"/../p54"]
from night import *
from freesail.core import replay
from freesail.api.session import ship_factory
def sig(log,n=0): return [(e.tick,e.kind,e.text[:190]) for e in list(log)[n:] if e.kind.startswith("signal.") or "light" in e.text.lower() and e.kind.startswith("lookout")]
if sys.argv[1]=="light":
    from tests.test_signal_guns import _company_by_night
    for miles in (1.9,.8):
        w,c=_company_by_night(miles,lantern=False); n=len(w.log)
        S.make_answer(S.vessel_locker(c),S.load_books("basic"),c.id,int(w.clock.tick),"her",light="night"); w.run(300)
        print("\n==",miles,sig(w.log,n)); print("signals:",w.submit("the signals").text); print("answer:",w.submit("answer the signal").text); print("repeat:",w.submit("repeat the signal").text); w.run(200); print("after",sig(w.log,n)[-3:]); print("strangers:",w.submit("the strangers").text[:300])
    w,c,t=scene(1.9,0,0,third=2.2); n=len(w.log); k=len(t.crew.log) if t.crew else 0; w.submit("make the signal to tack"); w.run(1800)
    print("\nthe enemy by, half an hour: his log",[(e.tick,e.kind,e.text[:150]) for e in list(t.crew.log)[k:] if e.kind.startswith(("signal","captain","lookout"))][:14] if t.crew else "far")
elif sys.argv[1]=="save":
    w,c,t=scene(1.9,1,1,third=2.5); print(w.submit("make the signal to tack").text[:90]); w.run(900); print(sig(w.log)[-4:])
    replay.save_to_file(w,sys.argv[2]); d=json.load(open(sys.argv[2])); json.dump({"digest":w.log.digest(),"log":[[e.tick,e.kind,e.text] for e in w.log.all()]},open(sys.argv[2]+".p","w"))
else:
    f=Path(sys.argv[2]); p=json.load(open(str(f)+".p")); j=Path(tempfile.mkdtemp()); shutil.copy(f,j)
    for g in (f,j/f.name):
        w,r=replay.load_report(g,ship_factory); print("\n",r.how,getattr(r,"road",""),"same log",w.log.digest()==p["digest"]); print(r.words)
        L=[[e.tick,e.kind,e.text] for e in w.log.all()]; print("first apart",next(((a,b) for a,b in zip(p["log"],L) if a!=b),None)); n=len(w.log); w.submit("make the signal to wear"); w.run(700); print("played on:",sig(w.log,n)[-3:])
