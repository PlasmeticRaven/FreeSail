"""The tow in a calm in every ship: what he is told, how fast, how her head comes round, cast off and the boat back. Plays and prints."""
import os,sys,math; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import mkboats, fight as F
from pathlib import Path
ns=mkboats
for p in sorted(Path("data/ships").glob("*.yaml")):
    s=p.stem
    if s.startswith("boat-"): continue
    Path(f"reader/play/c-{s}.yaml").write_text(ns.Y.format(s=s,kn=0.5).replace("orders:\n  - set plain sail\n  - heave to\n",""))
    w=F.begin("c-"+s); w.run(60); own=w.own; c=w.ship.spec.crew.complement; t=w.ship.spec.hull.displacement_kg/1000
    before=len([1 for _ in ()])
    e=w.submit("tow her with the boat to the NE")
    if e.kind=="order.rejected": print(f"{s:20} REFUSED {e.text[:170]}"); continue
    b=own.dealings.boat.boat_name; v=[]
    for m in (10,20,40,90): w.run(600 if m!=40 and m!=90 else (1200 if m==40 else 3000)); v.append(round(w.ship.dyn.speed*1.944,2))
    h=round(math.degrees(w.ship.heading))%360
    a=w.submit("the boat alongside"); w.run(120); z=w.submit("the boat").text[-60:]
    print(f"{s:20} {c:4} men {t:6.0f} t | {b} | kn at 10,20,40,90 min {v} | head {h} | {a.kind} | {z}"); sys.stdout.flush()
