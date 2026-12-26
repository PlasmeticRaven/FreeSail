# ruff: noqa
"""A reading asked where it is not to be had, in a game saved and opened again. python below.py make|open <dir> | words (cwd a tree)"""
import sys, json, shutil, tempfile
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from checkpoint_names import scenario_world
from freesail.core import replay
from freesail.api.session import ship_factory
st=lambda w: json.loads(json.dumps({str(k):(h.log.digest()[:12],len(h.log)) for k,h in w.hulls.items()}))
if sys.argv[1]=="words":
    for where in (["go below"],["go aloft"],["go to the hold"],["go to the boat"]):
        w=scenario_world(R/"data/scenarios/first-action.yaml",30); w.submit("captain: stand aside")
        for o in where: e=w.submit(o); print("==",o,e.kind,e.text[:90])
        w.run(120)
        for q in ("what is the depth","the speed","the enemy","the flags","the wind","the bearings","the chart","the barometer","the pump","the lee lurch"): print("    ",q,"->",w.submit(q).text[:170])
        print("     come on deck ->",w.submit("come on deck").kind); w.run(90); print("     the depth ->",w.submit("what is the depth").text[:90])
    sys.exit()
d=Path(sys.argv[2]); d.mkdir(exist_ok=True)
if sys.argv[1]=="make":
    for sc in ("encounter","first-action"):
        w=scenario_world(R/f"data/scenarios/{sc}.yaml",400); w.submit("steer north"); w.submit("go below"); w.run(60); e=w.submit("what is the depth"); print(sc,e.kind,e.text); w.run(60); w.submit("come on deck"); w.run(100)
        replay.save_to_file(w,d/f"{sc}.json"); a=st(w); w.run(300); (d/f"{sc}.was").write_text(json.dumps([a,st(w)]))
else:
    for f in sorted(d.glob("*.json")):
        a,b=json.loads(f.with_suffix(".was").read_text())
        for cp in (1,0):
            q=Path(tempfile.mkdtemp())/"g.json"; shutil.copy(f,q); cp and shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
            g,r=replay.load_report(q,ship_factory); x=st(g); g.run(300); print(f.stem,r.how,"opened",x==a,"on",st(g)==b,[t[:260] for t in r.words if "parted" in t],[e.text for e in g.log if "is the depth" in e.text or "you are in the" in e.text][:2],flush=True)
