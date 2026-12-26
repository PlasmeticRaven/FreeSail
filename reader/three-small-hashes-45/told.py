# ruff: noqa
"""first-action, who has the deck, noon, and saves. python told.py make <dir> | open <dir>   (cwd a tree)"""
import sys, json, shutil, tempfile
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from checkpoint_names import scenario_world
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.knowledge import players_person
def st(w): return json.loads(json.dumps({str(k):(h.log.digest()[:12],len(h.log)) for k,h in w.hulls.items()}|{"aside":w.captain.aside,"place":w.people.effective_place(players_person(w))}))
def said(w):
    K=("signal.private_reply","signal.private_judged","captain.aside","captain.carry_on","captain.stand_aside","master.works_here")
    return [(e.tick,e.kind.split(".")[-1],e.text[:60]) for e in w.log if e.kind in K]
H="steer north"; A="captain: stand aside"; C="captain: carry on"
# scene: (orders, save at, on to)
SC={"noon-his":([],5400,8000),"noon-mine":([(60,H)],5400,8000),"noon-mid":([],7300,9500),
 "reply-waiting":([(660,H)],700,1400),"reply-gone":([(660,H)],900,1500),"reply-his":([],700,1400),
 "back-before":([(660,H),(725,C)],900,1500),"back-after":([(660,H),(900,C)],1200,1800),"word":([(100,A)],400,1200),"word-at-660":([(660,A)],900,1500)}
d=Path(sys.argv[2]); d.mkdir(exist_ok=True)
if sys.argv[1]=="make":
    for n in sys.argv[3:] or SC:
        os_,at,to=SC[n]; w=scenario_world(R/"data/scenarios/first-action.yaml",0); r=[]
        for t,o in os_: w.run(t-w.clock.tick); e=w.submit(o); r.append((e.kind,e.text[:70]))
        w.run(at-w.clock.tick); replay.save_to_file(w,d/f"{n}.json"); s0=st(w); p=[]
        while w.clock.tick<to: w.run(300 if to-w.clock.tick>300 else to-w.clock.tick); p.append(w.people.effective_place(players_person(w)))
        (d/f"{n}.was").write_text(json.dumps([s0,st(w),to])); print(f"{n}: {r} saved {s0['place']} on {p}\n    ",said(w),flush=True)
else:
    for f in sorted(d.glob("*.json")):
        s0,s1,to=json.loads(f.with_suffix(".was").read_text())
        for cp in(1,0):
            q=Path(tempfile.mkdtemp())/"g.json"; shutil.copy(f,q); cp and shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
            g,r=replay.load_report(q,ship_factory); a=st(g); n=len(g.log); g.run(to-g.clock.tick); b=st(g)
            print(f"{f.stem:14} {r.how:12} opened {'THE SAME' if a==s0 else 'PARTS'} on {'THE SAME' if b==s1 else 'PARTS'}",[t[:300] for t in r.words if "parted" in t],"" if (a,b)==(s0,s1) else (said(g),b["place"],s1["place"]),flush=True)
