# ruff: noqa
"""The opening line and saves from the start of encounter. python line.py make|open <dir>; python line.py logs: in whose log it stands (cwd a tree)"""
import sys, json, shutil, tempfile
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from checkpoint_names import scenario_world
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.knowledge import players_person
st=lambda w: json.loads(json.dumps({str(k):(h.log.digest()[:12],len(h.log)) for k,h in w.hulls.items()}))
n=lambda w: [(k,e.tick) for k,h in w.hulls.items() for e in h.log if e.kind=="captain.has_her"]
if sys.argv[1]=="logs":
    for s in ("encounter","captive","squadron","first-action"):
        w=scenario_world(R/f"data/scenarios/{s}.yaml",600)
        for k,h in w.hulls.items():
            for e in h.log:
                if e.kind=="captain.has_her": print(s,"| in the log of",k,"(the player's)" if str(players_person(w).hull)==str(k) and k=="the ship" else "(he is aboard)" if w.followed==k else "",e.tick,e.text,flush=True)
    sys.exit()
d=Path(sys.argv[2]); d.mkdir(exist_ok=True)
if sys.argv[1]=="make":
    for at in (0,1,30,240):
        w=scenario_world(R/"data/scenarios/encounter.yaml",at); replay.save_to_file(w,d/f"at{at}.json"); a=st(w); w.run(600-at); (d/f"at{at}.was").write_text(json.dumps([a,st(w)])); print(at,n(w))
else:
    for f in sorted(d.glob("*.json")):
        a,b=json.loads(f.with_suffix(".was").read_text())
        for cp in (1,0):
            q=Path(tempfile.mkdtemp())/"g.json"; shutil.copy(f,q); cp and shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
            g,r=replay.load_report(q,ship_factory); x=st(g); g.run(600-g.clock.tick); print(f.stem,r.how,"opened",x==a,"on",st(g)==b,"said",n(g),[t[:200] for t in r.words if "parted" in t],flush=True)
