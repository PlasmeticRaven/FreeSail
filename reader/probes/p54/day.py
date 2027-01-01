"""V50: by day, the player's own `answer the signal`, and a game saved by one build and replayed by the other. `day.py save|load FILE`."""
import sys, json
sys.path[:0]=[__file__.rsplit("/",1)[0]]
from night import *
from freesail.core import replay
from freesail.api.session import ship_factory
from tests.test_between_hulls import _brig_alongside
if sys.argv[1]=="save":
    w,b,hull=_brig_alongside("world"=="x" and "" or 'ship "X": order heave to for a watch'); w.world_order('ship "X": under the orders of the ship'); e=w.world_order('ship "X": order make the signal to tack')
    n=0; print("her signal:",e.text[:200]); w.run(400); print("ours:",w.submit("answer the signal").text); w.run(300)
    w.submit("make the signal to wear"); w.run(600)
    for e in list(w.log)[n:]:
        if e.kind.startswith("signal"): print("  ",e.tick,e.kind,e.text[:170])
    print("hers:"); [print("  ",e.tick,e.kind,e.text[:170]) for e in b.crew.log if e.kind.startswith("signal")]
    json.dump({"save":json.loads(json.dumps(w.save(),default=str)),"digest":w.log.digest(),"hers":b.crew.log.digest(),"log":[[e.tick,e.text] for e in w.log.all()],"hlog":[[e.tick,e.text] for e in b.crew.log.all()]},open(sys.argv[2],"w"))
else:
    p=json.load(open(sys.argv[2])); w=replay.replay(p["save"],ship_factory); h=next(v.crew for v in w.vessels.vessels if v.crew is not None)
    print("replayed here: our log",w.log.digest()==p["digest"],"hers",h.log.digest()==p["hers"]); 
    for a,b in ((p["log"],w.log),(p["hlog"],h.log)):
        d=[(x,[e.tick,e.text]) for x,e in zip(a,b.all()) if x!=[e.tick,e.text]]; print("   first different:",d[:1])
