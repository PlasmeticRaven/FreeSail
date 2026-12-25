# ruff: noqa
"""Games saved on the trunk, opened on the trunk and on the stage by both roads and run on.
make <dir> | open <dir> <out.json>; then compare <a.json> <b.json>."""
import sys, json, shutil, hashlib
from pathlib import Path
what=sys.argv[1]
if what=="compare":
    a,b=(json.load(open(x)) for x in sys.argv[2:4])
    for k in a:
        x,y=a[k],b[k]; la,lb=x["log"],y["log"]
        first=next((i for i,(p,q) in enumerate(zip(la,lb)) if p!=q),None if len(la)==len(lb) else min(len(la),len(lb)))
        diff=[f for f in {*x["fields"],*y["fields"]} if x["fields"].get(f)!=y["fields"].get(f)]
        print(f"{k:28} log lines {len(la)}/{len(lb)}","SAME" if first is None else f"FIRST DIFFERS at {first}","| digest",x["digest"]==y["digest"],"| fields",len(x["fields"]),"differ",len(diff),sorted(diff)[:4],"| words",x["words"]==y["words"])
        if first is not None: print("    trunk:",la[first][:260] if first<len(la) else "-","\n    stage:",lb[first][:260] if first<len(lb) else "-")
        if x["words"]!=y["words"]: print("    trunk words:",[w[:150] for w in x["words"]],"\n    stage words:",[w[:150] for w in y["words"]])
    raise SystemExit
from freesail.core import replay
from freesail.api.session import ship_factory
d=Path(sys.argv[2]); d.mkdir(exist_ok=True)
def games():
    from tests.test_knowledge import world_at
    import officer_scenes as X
    from freesail.agents.agent import officer
    w=world_at()
    for o in ("tell the officer to set the royals","standing order \"a\": every 5 minutes then sound the well","standing order \"b\": every 5 minutes then tell the lookout to look sharp","take a fix","steer west"): w.submit(o)
    w.run(900); yield "nobody",w
    w=world_at(); w.submit("clear for action"); w.run(300); w.submit("tack ship"); w.submit("you may tack ship"); w.run(600); yield "nobody_guns",w
    w=world_at(); X.seat(w,officer,X.Mind()); w.submit("set the royals"); w.run(900); yield "officer_no_leave",w
    yield "officer_leave",X.play("plain")[0]
if what=="make":
    for n,w in games(): replay.save_to_file(w,d/f"{n}.json"); print(n,len(w.log))
else:
    OUT=sys.argv[3]
    from world_same import flat
    out={}
    for p in sorted(d.glob("*.json")):
        if p.stem.endswith("-r"): continue
        q=d/f"{p.stem}-r.json"
        if not q.exists(): shutil.copy(p,q)
        for road,f in (("checkpoint",p),("replay",q)):
            w,r=replay.load_report(f,ship_factory,replay_anyway=True); w.run(300)
            fields={k:hashlib.md5(repr(v).encode()).hexdigest()[:8] for k,v in flat(w.__dict__).items()}
            out[f"{p.stem} {road}"]=dict(log=[f"{e.tick} {e.kind} {e.text}" for e in w.log],digest=w.log.digest(),fields=fields,words=r.words); assert r.how==road
    json.dump(out,open(OUT,"w"))
