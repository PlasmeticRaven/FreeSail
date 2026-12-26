# ruff: noqa
"""A game of the trunk's with a captain, a scripted model, down in a boat of the Nancy's: made there, and taken up on another build. python older.py make <file> | open <file>
make: he hails, notes in his journal, and bids the oars. open: by each road: his acts there, who has her, and what his orders do now."""
import sys, json, tempfile, shutil
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.agents import tools as T, Fake, Reply
from freesail.world import boats as B
from tests import test_boat_command as C
f=Path(sys.argv[2])
if sys.argv[1]=="make":
    w=C._made(); x=C.nancy(w); a=C.Bid(w,x,C.captain); a.order("go to the boat"); print(a.order("hail the frigate: good day")[:120]); print(a.order("out oars")[:120]); T.call(a.h.world,a.h.station.name,"journal",{"note":"Cold in the boat."}); w.run(30); f.parent.mkdir(exist_ok=True); replay.save_to_file(w,f)
    d=json.loads(f.read_text()); print([(e.get("station"),[k for k in e if k in("order","line","note","state","seated","released")]) for e in d["station_acts"] if "boat" in str(e.get("station"))])
for road in("checkpoint","transcript","acts"):
    q=Path(tempfile.mkdtemp())/"g.json"; d=json.loads(f.read_text())
    if road=="acts": d|={"build":C.__dict__.get("ANOTHER",{"name":"another","rules":"0"*16}),"builds":[{"name":"another","rules":"0"*16}]}
    q.write_text(json.dumps(d))
    if road=="checkpoint": shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
    g,r=replay.load_report(q,ship_factory,replay_anyway=True); v=g.vessels.find("Nancy"); b=B.manned_hull(g,v.crew)
    print("==",road,r.how,r.road,"| commander",repr(getattr(v.crew.dealings.boat,"commander",None)),"| stations in her",list(b.agents),"| boat log",[(e.kind,e.text[:60]) for e in b.log if "hail" in e.kind.lower() or "ail" in e.text][:2],"| journals",[(k,[e.text for e in j.entries][-1:]) for h in g.hulls.values() for k,j in (h.__dict__.get("agent_journals") or {}).items()][:3])
    for h in list(b.agents.values()):
        h.save_fn=lambda *_:None; h.model=Fake([Reply()],loop=True)
        for t in("out oars","give way","come aboard"):
            e=T.call(b,h.station.name,"submit_order",{"text":t}); print("     ",t,"->",str(e)[:150]); g.run(3)
        g.run(300); print("      home:",v.crew.people.captain.hull,"| station",h.station.name,"commander",repr(v.crew.dealings.boat.commander))
