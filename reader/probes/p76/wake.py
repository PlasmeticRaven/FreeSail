"""V75: a model's wake through a wear; after a save and its load; a ship with no walls, drawn. TAG from a tree's root."""
import sys,tempfile,hashlib,math; sys.path[:0]=["."]; sys.path.insert(0,"/tmp/claude-0/s/189813301343/scratchpad/p71")
import gs; from pathlib import Path
from freesail.core import replay; from freesail.api.session import ship_factory
from freesail.api import queries
TAG=sys.argv[1]; gs.OUT=Path("/tmp/claude-0/s/189813301343/scratchpad/p76/o")
def h(n): 
    from PIL import Image; return hashlib.sha256(Image.open(gs.OUT/f"{n}.png").convert("RGB").tobytes()).hexdigest()[:12]
def wk(w): k=queries.snapshot(w).get("wake"); return k and (len(k["road"]),k["road"][-1],k["run"])
w=gs.world(wind=20); gs.say(w,"set plain sail"); w.run(900); gs.say(w,"wear ship"); w.run(60)
gs.shot(w,f"{TAG}-wear60",150,orbit=True); gs.shot(w,f"{TAG}-wear60-up",180,orbit=True); print("wake",wk(w))
d=Path(tempfile.mkdtemp()); replay.save_to_file(w,d/"s.json"); g,r=replay.load_report(d/"s.json",ship_factory); print("loaded",r.how,wk(g)); gs.shot(g,f"{TAG}-loaded",150,orbit=True); g.run(20); print("20 s on",wk(g)); gs.shot(g,f"{TAG}-loaded20",150,orbit=True); g.run(60); w.run(80); print("80 s on",wk(g),"played",wk(w),"same log",[e.text for e in g.log]==[e.text for e in w.log]); gs.shot(g,f"{TAG}-loaded80",150,orbit=True)
for s in ("brig-16","cutter-10","74-gun","schooner"):
    f=sorted(Path("data/ships").glob(f"*{s.split('-')[0]}*.yaml"))
    f=[x for x in f if not x.stem.startswith("boat")][:1]
    if not f: continue
    n=f[0].stem; w=gs.world(ship=n,wind=14); w.submit("set plain sail"); w.run(600); gs.shot(w,f"{TAG}-{n}",120,orbit=True); gs.shot(w,f"{TAG}-{n}-qd",40); print(n,h(f"{TAG}-{n}"),h(f"{TAG}-{n}-qd"),"wake" in queries.snapshot(w),flush=True)
