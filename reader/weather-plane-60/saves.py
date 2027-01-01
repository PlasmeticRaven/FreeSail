# ruff: noqa
"""`make <dir>` on the trunk, `open <dir>` on the hash: games with a pinned fog and with none, aboard and in the boat; and one begun 350 km out in the systems' rain, in the boat."""
import sys,json,shutil
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from tests.test_crews import world_at
from freesail.core import replay
from freesail.api.session import ship_factory
d=Path(sys.argv[2]); FOG={"sky":"thick","weather":"fog","visibility":"a cable"}
SHIP=[{"description":"merchant brig","name":"Betsey","nation":"britain","position":{"lat_deg":49.5,"lon_deg":-5.43},"goal":"bound for Falmouth","intent":"bound for Falmouth"}]
CASES={"aboard, a fog pinned":(dict(sky=FOG),0),"aboard, none":({},0),"in the boat, none pinned":({},1),"in the boat, a fog pinned":(dict(sky=FOG),1),"in the boat, 350 km out in rain, none pinned":(dict(ship_x=350000.0),1),"the brig followed, none pinned":({},2),"the brig followed, 350 km out":(dict(ship_x=350000.0),2),"aboard, 350 km out, the brig a hull twenty miles off":(dict(ship_x=350000.0),3)}
def logs(w): return {k:[(e.tick,e.kind,e.text) for e in h.log] for k,h in w.hulls.items()}
if sys.argv[1]=="make":
    shutil.rmtree(d,ignore_errors=True); d.mkdir(parents=True)
    for i,(n,(kw,how)) in enumerate(CASES.items()):
        w=world_at(49.5,-5.5,climatology=True,ships=[dict(x)|({"position":{"lat_deg":49.5,"lon_deg":-5.0}} if how==3 else {}) for x in SHIP],**kw); w.submit("set plain sail"); w.submit("heave to"); w.run(600)
        if how==1: t=w.submit("go to the launch").text; w.run(1800)
        if how==2: w.follow("Betsey"); w.run(1800)
        if how==3: w.follow("Betsey"); w.follow("the ship"); w.run(1800)
        replay.save_to_file(w,d/f"{i}.json"); (d/f"{i}.logs").write_text(json.dumps(logs(w))); print(n,"|",w.followed,w.conditions.weather,"| the ship",w.first_hull.conditions.weather)
else:
    for i,n in enumerate(CASES):
        was=json.loads((d/f"{i}.logs").read_text()); data=json.loads((d/f"{i}.json").read_text()); out=[]
        for road in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            try:
                if road=="checkpoint": w,r=replay.load_report(d/f"{i}.json",ship_factory); road=r.how
                else: w=replay.replay(data,ship_factory,road=road)
                now=json.loads(json.dumps(logs(w))); part=[k for k in was if was[k]!=now.get(k)]; a=""
                for k in part[:1]:
                    A,B=was[k],now.get(k) or []; j=next((j for j,(x,y) in enumerate(zip(A,B)) if x!=y),min(len(A),len(B))); a=f" {k}: was {A[j:j+1]} is {B[j:j+1]}"
                said=" ".join(getattr(r,"words",[]))[:420] if road=="checkpoint" else ""; out.append(f"{road}: "+("same logs" if not part else "PARTS at"+a[:330])+(" || the load: "+said if said else ""))
            except Exception as x: out.append(f"{road}: {type(x).__name__} {str(x)[:150]}")
        print("==",n,*out,sep="\n     ",flush=True)
