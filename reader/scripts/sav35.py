import sys,json,hashlib
from pathlib import Path
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.core import replay
from freesail.api.session import ship_factory
d=Path("../sv35"); d.mkdir(exist_ok=True)
def st(w): return {h:hu.log.digest()[:12] for h,hu in w.hulls.items()},[(v.id,round(v.position.lat_deg,8),round(v.position.lon_deg,8)) for v in w.vessels.vessels if v.position]
if sys.argv[1]=="make":
    for n,m in (("merchant-intent",45),("dispatches-falmouth",50)):
        sf=load_scenario(f"data/scenarios/{n}.yaml"); w=make_scenario_world(sf); begin(w,sf); w.run(m*60); replay.save_to_file(w,d/f"{n}.json"); a=w.captain; print(n,w.clock.tick,a.state,a.leg_i,[l.kind for l in a.legs]); w.run(5400); (d/f"{n}.after").write_text(json.dumps(st(w)))
else:
    for p in sorted(d.glob("*.json")):
        for cp in (True,False):
            c=p.with_suffix(".checkpoint"); q=c.with_suffix(".hid")
            if not cp: c.rename(q)
            try: w,r=replay.load_report(p,ship_factory)
            finally:
                if not cp: q.rename(c)
            w.run(5400); print(p.stem,r.how,"the same 90 minutes on:",json.loads(json.dumps(st(w)))==json.loads(p.with_suffix(".after").read_text()),[x[:200] for x in r.words])
