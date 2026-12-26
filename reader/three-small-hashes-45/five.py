# ruff: noqa
"""Orders in the first five minutes. python five.py make <dir> | open <dir>
carry: an order at 30 s, 'captain: carry on' at 120. order: an order at 30 s. first: an order before the clock has moved. query: a question at 30 s. book: a standing order at 30 s. none: nothing."""
import sys, json, shutil, tempfile
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from checkpoint_names import scenario_world
from freesail.core import replay
from freesail.api.session import ship_factory
def st(w): return {str(k):(h.log.digest()[:12],len(h.log)) for k,h in w.hulls.items()}|{"aside":w.captain.aside,"begun":getattr(w,"begun_with","-")}
def said(w): return [(e.tick,e.kind,e.text[:95]) for e in w.log if e.kind in("captain.aside","captain.has_her","captain.carry_on")]+[(e.tick,"HIS",e.text[:70]) for e in w.log if e.text.startswith("By the captain, ")][:1]
SC={"carry":[(30,"steer north"),(120,"captain: carry on")],"order":[(30,"steer north")],"first":[(0,"steer north")],"query":[(30,"where am i")],"book":[(30,'standing order "x": every hour then heave the lead')],"twice":[(30,"steer north"),(60,"captain: carry on"),(90,"steer east")],"none":[]}
d=Path(sys.argv[2]); d.mkdir(exist_ok=True)
if sys.argv[1]=="make":
    for scn,n in [("encounter",n) for n in SC]+[(s,"order") for s in sys.argv[3:]]:
        w=scenario_world(R/"data"/"scenarios"/f"{scn}.yaml",0); b=getattr(w,"begun_with","-"); i=[next(k for k in e if k!="tick" and k!="actor") for e in w.inputs]; p=d/f"{scn}-{n}"
        for t,o in SC[n]:
            w.run(t-w.clock.tick) if t>w.clock.tick else None; e=w.submit(o)
        w.run(150-w.clock.tick); replay.save_to_file(w,p.with_suffix(".json")); s0=st(w); w.run(300); replay.save_to_file(w,d/f"{scn}-{n}-late.json"); s1=st(w); p.with_suffix(".was").write_text(json.dumps([s0,s1])); (d/f"{scn}-{n}-late.was").write_text(json.dumps([s1,None]))
        print(f"{scn}-{n}: begun_with {b} of inputs {i} | aside {w.captain.aside}",said(w),flush=True)
else:
    for f in sorted(d.glob("*.json")):
        s0,s1=json.loads(f.with_suffix(".was").read_text())
        for cp in(1,0):
            q=Path(tempfile.mkdtemp())/"g.json"; shutil.copy(f,q); cp and shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
            g,r=replay.load_report(q,ship_factory); a=json.loads(json.dumps(st(g))); s0.pop("begun",0); a.pop("begun",0); same=a==s0
            on=""
            if s1: g.run(300); a=json.loads(json.dumps(st(g))); a.pop("begun",0); s1.pop("begun",0); on=f"| 5 min on {a==s1}"
            print(f"{f.stem:28} {r.how:10} {'THE SAME' if same else 'PARTS'} {on}",[t[:240] for t in r.words if "parted" in t],"" if same and "False" not in on else said(g),flush=True)
